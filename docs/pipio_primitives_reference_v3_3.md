# pipio — Primitive Reference v3.3
*How to build pipelines in `[]` style*

```python
# Quick start
from pipio import let, transform, call, each, item, i, when, skip_if, \
    loop, until, repeat, parallel, attempt, use, log, warn, error, \
    measure, result, return_, mutate, ref, throw, state
from pipio.run import Context, run, validate, describe
```

---

## Before you start: three things to understand

### 1. A pipeline is data, not a call graph

Calling a primitive does nothing. It returns a node object. Nothing executes until
`run(pipeline, ctx)` is called.

```python
# This does not execute anything. It builds a data structure.
pipeline = [
    let(config=read_config),
    let(df=load_data),
    let(_=write_output),
]

# This executes it.
run(pipeline, ctx)
```

This means the full pipeline can be inspected, validated, and described before any I/O
happens. `validate(pipeline, ctx)` catches dependency errors at plan time.
`describe(pipeline)` prints a human-readable plan.

### 2. Context is the environment

`Context` is a frozen dataclass you construct before calling `run()`. It holds
everything that is known before the pipeline starts and does not change during it:
configuration values, flags, entity names, and injected strategies.

```python
ctx = Context(
    entity="msdyn_emission",
    base_path="/mnt/raw",
    initial_load=False,
    process_custom_dimensions=True,
)

run(pipeline, ctx)
```

Flat fields on `Context` are injected into step functions by name — a step function
that declares `entity` as a parameter receives `ctx.entity` automatically. You never
pass `ctx` around manually.

Field values may be callables. The runner resolves them lazily at first injection —
the callable is called once and the result cached for the remainder of the run. This
covers environments like MS Fabric notebooks where some parameters are not available
at module load time and must be retrieved at runtime:

```python
ctx = Context(
    entity="msdyn_emission",
    change_token=lambda: get_notebook_param("change_token"),
)
```

Strategies are the dependency injection mechanism for platform-specific concerns. A
pipeline declares *what* it needs (`connection`, `writer`, `executor`) — not *how*
those work. Concrete implementations live in `ctx.strategies` and are injected by key
name like any other parameter. Moving from Fabric to Databricks means swapping strategy
implementations in `Context`, not touching the pipeline or step functions. See the
Strategies reference for the full model.

To swap behaviour in tests, construct a different `Context`. The pipeline is
untouched.

```python
ctx_test = Context(
    entity="msdyn_emission",
    connection=MockConnection(),
    base_path="/tmp/test",
    initial_load=True,
)
```

### 3. The runner injects arguments by name

You never pass arguments to step functions in the pipeline definition. The runner
resolves them automatically at call time by matching parameter names against:

1. Bindings produced by earlier `let` steps (in order)
2. Flat fields on `Context`
3. Strategy instances in `ctx.strategies` — see the Strategies reference
4. The `state` accumulator object
5. `ctx` itself, if the parameter is annotated `Context`

```python
# Step function declares what it needs by name
def build_query(connection, entity, change_token):
    ...

# Pipeline just names the function — no args
let(query=build_query)
# runner calls: build_query(connection=ctx.connection, entity=ctx.entity,
#                           change_token=<from bindings>)
```

If a parameter cannot be resolved, `InjectionError` is raised at plan time by
`validate()`, not silently at runtime.

---

### 4. What `run()` returns

```python
summary, results = run(pipeline, ctx)
```

`results` is the pipeline's declared output namespace — a flat, immutable KV object
containing everything written via `result(...)` calls. Attribute access:
`results.record_count`, `results.enriched_df`, and so on.

`summary` is pipio's account of what happened mechanically:

```python
summary.status      # "complete" | "partial" | "failed"
summary.succeeded   # bool
summary.duration    # float seconds
summary.steps       # execution trace — one record per step
summary.errors      # collected errors from parallel branches and fault routing
summary.manifest    # per-entity record counts, timings, schema fingerprints
summary.state       # full run accumulator — frozen snapshot at run completion
```

The two are independent concerns. `results` is what the pipeline promised its caller —
the declared contract. `summary` is for inspection, debugging, and persistence. When
serializing `RunSummary` for a database, `summary.state` can be excluded via a
serializer — the object is richer than what needs to be persisted.

On fatal error, `run()` raises `PipelineError`. Partial execution state is not lost:

```python
try:
    summary, results = run(pipeline, ctx)
except PipelineError as e:
    e.summary   # RunSummary up to point of failure — includes partial state
    e.cause     # original exception
    raise
```

---

## How to write a step function

A step function is any plain Python callable. It declares what it needs as parameters
and the runner provides them. It has no pipio imports and no knowledge of the pipeline
it lives in.

```python
# A complete step function — pure Python, no pipio
def enrich_dataframe(df, entity, join_config):
    """
    df          — injected from bindings (produced by an earlier let)
    entity      — injected from Context
    join_config — injected from bindings
    """
    return df.join(join_config.lookup_table, on=entity, how="left")
```

**Rules:**

- Declare parameters by the names you want injected. Order does not matter.
- Return a value to bind it (via `let`). Return `None` or omit `return` for side
  effects (via `let(_=fn)` or bare callable).
- Step functions are called once per invocation — they are not generators or async
  (unless your executor supports it).
- Keep step functions pure where possible. If you need to write to shared state,
  declare `state` as a parameter.

```python
def record_result(state, entity, record_count):
    state.append("results", {"entity": entity, "records": record_count})
```

Step functions should be independently testable with no pipeline involved:

```python
def test_enrich_dataframe():
    df = spark.createDataFrame(...)
    result = enrich_dataframe(df, entity="msdyn_emission", join_config=mock_config)
    assert result.count() == expected
```

---

## A first pipeline

Before the full primitive reference, here is a small but complete pipeline showing how
the pieces fit together:

```python
from pipio import let, when, log, result, return_, ref
from pipio.run import Context, run

def load_records(connection, entity):
    return connection.query(entity)

def write_records(df, base_path, entity):
    df.write.parquet(f"{base_path}/{entity}")
    return df.count()

pipeline = [
    let(config=read_config),
    log("Starting {config.entity}"),

    when(ref("config").skip_run, [
        log("skipped — {config.skip_reason}"),
        return_(),
    ]),

    let(df=load_records),
    let(record_count=write_records),

    result("record_count", ref("record_count")),
]

ctx = Context(
    entity="msdyn_emission",
    connection=OAuthConnection(...),
    base_path="/mnt/raw",
)

summary, results = run(pipeline, ctx)
```

Reading top to bottom: load config, log start, exit early if disabled, load records,
write them, declare the output. `load_records` and `write_records` receive their
arguments by injection — `connection`, `entity`, and `base_path` all come from
`Context` automatically.

---

## Primitives

---

## Bindings — `let`, `ref`, `mutate`, `state`

These four are the vocabulary for values in a pipeline. `let` introduces a value.
`ref` reads into one. `mutate` writes into one. `state` accumulates across the entire
run.

---

### `let` — introduce a value

`let` calls a function, binds the return value to a name, and makes that name available
to every subsequent step. It is the primary way to introduce values into a pipeline.

```python
let(name=fn)
let(name=fn, name2=fn2, ...)   # multiple bindings in one block
let(_=fn)                       # call fn, discard result (side effect)
```

**Single binding:**

```python
[
    let(connection=open_connection),
    let(config=read_config),
    let(df=load_dataframe),
    let(_=write_output),    # side effect — return value discarded
]
```

**Multiple bindings in one block:**

Declaration order is dependency order within a single `let` call. A binding can
reference names produced by earlier bindings in the same block. `validate()` enforces
this — it raises `ValidationError` if a binding references a name not yet produced
within the same block.

```python
[
    let(
        ingest_config=read_ingest_config,        # no dependencies
        join_config=read_join_config,             # no dependencies
        picklist_columns=read_picklist_columns,  # depends on ingest_config ↑
        related_tables=load_related_tables,       # depends on ingest_config ↑
        raw_df=load_primary_df,                   # no dependencies
    ),
]
```

The grouping is documentation. Names in the same `let` block are independent of each
other. Names in a later `let` block depend on something from an earlier block.

```python
[
    let(raw_df=load_primary_df),
    let(enriched_df=enrich),    # enrich(raw_df, ...) — raw_df injected from bindings
]
```

**Bare callables as side effects:**

A plain function in the pipeline list is shorthand for `let(_=fn)`.

```python
[
    let(df=load_data),
    write_checkpoint,       # same as let(_=write_checkpoint)
    let(_=write_final),
]
```

**`let` always produces a new value.** Reassigning the same name produces a new binding
— it does not mutate the previous one. This is pure.

```python
[
    let(entity=load_entity),
    let(entity=transform("entity", enrich, resolve_display_name)),  # new value, same name
]
```

---

### `ref` — read from a binding

`ref` builds expressions that cannot be written as plain strings: attribute access,
index access, dict key access, and comparison predicates. Use a plain string `"name"`
wherever a primitive just needs a binding name. Use `ref("name")` when you need to do
something with the value.

**Attribute access:**

```python
each(ref("config").entities, [...steps])
when(ref("config").flags.send_alerts, [...])
let(name=ref("entity").display_name)
```

**Dict and index access:**

```python
let(first_page=ref("pages")[0])
let(entity_cfg=ref("config")["entity_settings"])
```

**Comparison predicates:**

```python
when(ref("record_count") > 0, [...])
when(ref("status") == "active", [...], otherwise=[...])
when(ref("mode") != "dry_run", [...])
```

Supported operators: `==`, `!=`, `<`, `<=`, `>`, `>=`.

**Boolean combinators — `&` and `|`:**

Use `&` (and) and `|` (or) to combine `ref` predicates. You must use `&` / `|` — not
`and` / `or`. Python's `and` / `or` short-circuit at the interpreter level and cannot
be overloaded; they will silently evaluate to a plain Python boolean rather than a
predicate node.

```python
# ✓ Correct
when(ref("is_active") & ref("has_records"), [
    let(_=process),
])

when((ref("mode") == "full") | (ref("mode") == "rebuild"), [
    let(df=full_load),
], otherwise=[
    let(df=delta_load),
])

when(
    (ref("record_count") > 0) & (ref("status") == "active"),
    [let(_=write_output)],
)

# ✗ Wrong — evaluates immediately in Python, ref node is lost
when(ref("mode") == "full" and ref("record_count") > 0, [...])
```

**`.set()` — write to a path:**

`ref` also has a write side. `ref("name").path.set(fn)` produces a step that resolves
the binding, calls `fn` with injected arguments, and writes the result to the specified
path on the bound object. Python's syntax makes it impossible to express left-hand path
writes any other way in `[]` style.

```python
ref("binding").attr.set(fn)       # attribute write
ref("binding")[key].set(fn)       # index / dict key write
ref("binding").a.b.set(fn)        # chained path write
```

`.set()` produces a step with no return value and no binding. The mutation is the
effect. `.set()` takes a callable — to write a fixed value, wrap it:

```python
ref("config")["active"].set(lambda: True)
ref("entity").status.set(call(resolve_status, mode="strict"))
```

In top-level pipeline lists, prefer `mutate` (below) — it makes the impurity visible
at a glance. `.set()` is most natural inside `transform` chains or `each` bodies.

---

### `mutate` — deliberate in-place mutation

`mutate` writes to a path on an existing bound object. It is explicitly named to signal
impurity. Every other primitive in pipio either introduces a new value (`let`,
`transform`) or reads from one (`ref`). `mutate` is the one that reaches into an
existing object and changes it in place.

```python
mutate(ref("binding").attr, fn)
mutate(ref("binding")[key], fn)
mutate(ref("binding").a.b.c, fn)
```

The first argument is a `ref` path expression. The second is a callable called with
injected arguments. The result is written to that path. No binding is produced.

```python
[
    let(entity=load_entity),
    mutate(ref("entity").display_name, compute_display_name),
    mutate(ref("entity").status, resolve_status),
    let(_=write_entity),
]
```

A developer scanning a pipeline sees `let`, `let`, `mutate`, `let` and immediately
knows: something impure happens there. The name is the warning.

`mutate(ref("x").attr, fn)` and `ref("x").attr.set(fn)` produce the same AST node —
`mutate` is the preferred spelling in pipeline lists, `.set()` in chained expressions.

**`mutate` is a last resort.** Reach for `let` or `transform` first:

```python
# Prefer this — let reassigns, pure
let(entity=transform("entity", enrich, resolve_display_name))

# Use mutate only when you genuinely need to change an object's internals
mutate(ref("entity").audit_trail, append_audit_entry)
```

---

### `state` — accumulate across the run

`state` is the mutable accumulator for the entire run. Bindings produced by `let` are
ephemeral — local to one pipeline invocation and invisible across a parallel join.
`state` is not. It is created at the start of `run()` and returned as a frozen snapshot
when the run completes.

**Receiving `state` in a step function:**

Declare `state` as a parameter — the runner injects it automatically.

```python
def record_result(state, entity, record_count):
    state.append("results", {"entity": entity, "records": record_count})
```

**Two equivalent styles:**

```python
# Attribute style — preferred
state.record_count = 42
value = state.record_count

# Method style — explicit
state.set("record_count", 42)
value = state.get("record_count")
state.update("record_count", lambda n: n + 1)   # atomic read-modify-write
```

**Parallel-safe accumulation:**

Inside parallel branches, use `state.append` and `state.increment`. Do not use
read-then-write inside parallel branches — they are separate operations and will race.

```python
state.append("results", item)         # atomic list append — safe in parallel
state.increment("total_records", n)   # atomic integer accumulation — safe in parallel
```

**`state()` — read accumulator in pipeline expressions:**

To use a state value as a condition, loop guard, or `each` source, use `state()` from
`pipio.run`. It resolves directly to `ctx.state`, bypassing bindings — so it is safe
even if a binding named `"state"` exists.

```python
state("key")            # resolves to ctx.state.key
state("key").attr       # attribute access
state("key")[0]         # index access
state("key") > 0        # comparison — same operators as ref
```

```python
def set_has_more(state, page):
    state.has_more = len(page) > 0

[
    let(page=fetch_first_page),
    set_has_more,
    loop(state("has_more"), [
        let(page=fetch_next_page),
        set_has_more,
        let(_=write_page),
    ]),
]
```

```python
[
    each("entities", [let(_=process_entity)]),
    when(state("error_count") > 0, [
        throw(PipelineError("{error_count} entities failed")),
    ]),
]
```

**As an `each` source:**

```python
[
    each(state("pending_items"), [
        let(_=process_item),
    ]),
]
```

**Why not `ref("state")`:**

`ref` resolves bindings before ctx fields. If any step has produced a binding named
`"state"` via `let(state=...)`, `ref("state")` would silently resolve to that binding
instead of the accumulator. `state()` bypasses bindings entirely and always resolves to
`ctx.state`. Use `state()` whenever you mean the run accumulator.

**`state()` reads; step functions write.** There is no `state("key", value)` write form
— mutation always happens inside a step function that declares `state` as a parameter.
`state()` is read-only in the pipeline expression layer.

**What belongs in state:** record counts and per-entity outcomes, errors from parallel
branches, delta links saved for the next run, any value the caller needs after `run()`
returns.

**What must never go in state:** DataFrames (write to storage; put the path in state),
connections or sessions (these live in `ctx`), intermediate values that only one step
needs (those belong in bindings).

Two parallel branches writing the same scalar key raises `ParallelStateConflict`.
Design parallel branches to write to independent keys (`state.emission_result`,
`state.facility_result`) and aggregate in a sequential step after the join.

`run()` returns a frozen snapshot of state on `summary.state` when execution completes.
Step functions never call `state.snapshot()` — the runner does that.

---

## Iteration — `each`, `item`, `i`

---

### `each` — iterate over a collection

`each` runs a block of steps once for every item in a collection. The collection is
named by a binding name string or a `ref()` expression. `each` is a scope boundary —
bindings produced inside the body are local to each iteration and do not survive it.

```python
each("binding_name", [...steps])
each(ref("config").entities, [...steps])
```

**Basic iteration:**

```python
[
    let(entity_schemas=fetch_entity_schemas),
    each("entity_schemas", [
        let(pages=fetch_pages),
        let(df=parse_pages),
        let(_=write_raw),
    ]),
]
```

Step functions inside `each` can declare `item` or `i` as parameters and receive them
automatically via injection.

```python
def process_page(df, item, i):
    # item = current page object
    # i    = zero-based index in the collection
    ...

[
    each("pages", [process_page]),
]
```

**Iterating over an attribute of a binding:**

```python
[
    let(config=read_config),
    each(ref("config").entities, [
        let(pages=fetch_pages),
        let(_=write_raw),
    ]),
]
```

**`return_` inside `each` acts as `break`:**

`each` is a scope boundary. `return_` exits the iteration loop and continues with the
next step after `each`. It does not exit the enclosing pipeline. This differs from
Python, where `return` inside a `for` loop exits the entire function.

```python
[
    each("entities", [
        let(schema=fetch_schema),
        when(ref("schema").is_empty, [
            return_(),    # stops iterating — continues after the each block
        ]),
        let(_=process_entity),
    ]),
    let(_=summarise),    # still runs
]
```

---

### `item()` — current iteration value

`item()` is only meaningful inside an `each` body. It refers to the current item —
the value itself, not its index. Declare `item` as a step function parameter for
automatic injection, or use `item()` inside `call` to pass it as a fixed argument.

```python
# Injected by name
def process(df, item):
    return df.filter(col("id") == item.id)

# Passed as a fixed argument
each("picklist_columns", [
    call(decode_picklist, column_name=item()),
])

# Attribute access on the current item
each("columns", [
    call(rename_column, from_=item().source, to=item().target),
])
```

`item()` has no meaning outside `each`.

---

### `i()` — current iteration index

`i()` is only meaningful inside an `each` body. It refers to the zero-based position
of the current item. Declare `i` as a step function parameter for injection, or use
`i()` inside `call`.

```python
each("pages", [
    call(process_page, page_number=i()),
])
```

Use `item()` for the value. Use `i()` for the position.

---

## Conditional — `when`, `skip_if`, `throw`

---

### `when` — conditional branch

`when` is pipio's unified branching primitive. It handles single conditions, multiple
conditions, comparison predicates, and (inside `attempt`) exception-type conditions.

`when` is **not** a scope boundary. `return_` inside a `when` branch exits the
enclosing pipeline — the same behaviour as `return` inside a Python `if` block.

**Single condition — binding name:**

```python
when("condition_name", [...then_steps])
when("condition_name", [...then_steps], otherwise=[...else_steps])
```

```python
[
    let(config=read_config),
    when("config.send_alerts", [
        let(_=notify_team),
    ]),
]
```

**With `otherwise`:**

```python
[
    let(initial_load=check_initial_load),
    when("initial_load",
        [let(df=full_load)],
        otherwise=[let(df=delta_load)],
    ),
]
```

**Comparison predicate:**

```python
when(ref("record_count") > 0, [let(_=write_output)])

when(ref("mode") == "full", [
    let(df=full_load),
], otherwise=[
    let(df=delta_load),
])

# Boolean combinators — & and |, not 'and'/'or'
when(ref("is_active") & ref("has_records"), [let(_=process)])
when((ref("mode") == "full") | (ref("mode") == "rebuild"), [let(df=full_load)])
```

**Multiple conditions — first match wins:**

```python
when(
    (ref("mode") == "full",    [let(df=full_load)]),
    (ref("mode") == "delta",   [let(df=delta_load)]),
    (ref("mode") == "dry_run", [let(df=noop)]),
    otherwise=[let(_=raise_unknown_mode)],
)
```

**`when` inside `transform`:**

A `when` inside a `transform` chain applies conditionally to the threaded value. If the
condition is falsy the threaded value passes through unchanged.

```python
let(df=transform("raw_df",
    join_lookups,
    when("process_custom_dimensions", expand_custom_dimensions),
    add_audit_metadata,
))
```

---

### `skip_if` — skip a single step

`skip_if` skips one step (or block) if a condition is true. Shorthand for `when` with
no `otherwise`.

```python
skip_if("condition_name", step)
skip_if("condition_name", [...steps])
```

```python
[
    skip_if("config.skip_validation", validate_schema),
    let(df=load_data),
]
```

---

### `throw` — raise from a `when` branch

`throw` raises a named exception from within a pipeline. It is only meaningful inside
a `when` branch — use it to turn a data condition into a named error. Placeholders in
the message are resolved from bindings at runtime.

```python
throw(ErrorClass("message with {binding} placeholders"))
```

```python
[
    let(df=load_data),
    when("df_is_empty", [
        throw(NoRecordsError("{entity} returned no records")),
    ]),
]
```

Combined with `attempt` for exception-type routing:

```python
attempt(
    let(df=fetch_data),
    otherwise=when(
        (NotFoundError,       [let(df=load_from_cache)]),
        (NonRecoverableError, [throw(PipelineError("unrecoverable: {entity}"))]),
    ),
)
```

`throw` always raises — it does not return.

---

## Transform — `transform`, `call`

---

### `transform` — thread a value through a chain

`transform` passes one value through a sequence of steps. The output of each step
becomes the **first positional argument** of the next. Other parameters are still
injected by name from bindings and `Context`. Use it when a single value is being
progressively transformed and naming every intermediate state would add noise.

`transform` must always be used inside `let` — the result needs a name.

```python
let(name=transform(source, step1, step2, ...))
```

**Form 1 — start from an existing binding:**

```python
[
    let(raw_df=load_primary_df),
    let(enriched_df=transform("raw_df",
        join_lookups,           # join_lookups(raw_df, ...)
        resolve_multi_lookups,  # resolve_multi_lookups(<result>, ...)
        add_audit_metadata,
        apply_column_mappings,
    )),
]
```

**Form 2 — start from a function:**

```python
[
    let(enriched_df=transform(
        load_primary_df,       # called first — return value starts the chain
        join_lookups,
        resolve_multi_lookups,
        add_audit_metadata,
    )),
]
```

One rule covers both: the first argument returns the value that threads through the
rest, whether it is a binding name or a function.

**`each` and `when` are valid steps inside a `transform` chain:**

```python
[
    let(enriched_df=transform("raw_df",
        join_lookups,
        each("picklist_columns",
            # decode_picklist(raw_df, column_name=<item>) — raw_df still threaded first
            call(decode_picklist, column_name=item()),
        ),
        when("process_custom_dimensions",
            expand_custom_dimensions,   # receives threaded value as first arg
        ),
        add_audit_metadata,
    )),
]
```

A `return_` inside the `each` body exits that inner `each` only — the `transform` chain
continues with the next step.

---

### `call` — fix arguments at definition time

`call` wraps a function with specific keyword arguments fixed at pipeline definition
time. The runner still injects remaining parameters by name. Inside `transform`, the
threaded value is still passed as the first positional argument — `call` only fixes
keyword arguments on top of it.

Use `call` when the same function appears multiple times in a pipeline with different
fixed arguments — a case injection alone cannot handle, since there is only one binding
per name.

```python
call(fn, kwarg=value)
call(fn, kwarg=item())    # fixed arg from iteration context
```

```python
[
    let(df=transform("raw_df",
        # decode_picklist(raw_df, column_name="statecode") — raw_df still threaded
        call(decode_picklist, column_name="statecode"),
        call(decode_picklist, column_name="statuscode"),
        call(decode_picklist, column_name="msdyn_category"),
    )),
]
```

**Prefer `each + item()` when the fixed arguments form a collection:**

```python
[
    let(enriched_df=transform("raw_df",
        each("picklist_columns",
            call(decode_picklist, column_name=item()),
        ),
    )),
]
# ctx = Context(picklist_columns=("statecode", "statuscode", "msdyn_category"))
# Adding a new column = one word change in Context. Pipeline untouched.
```

`call` preserves the original function name for `describe()` output.

---

## Control flow — `loop`, `until`, `repeat`

---

### `loop` — while a condition is truthy

`loop` runs its body repeatedly while a named binding is truthy. The binding is
re-evaluated after each iteration.

```python
loop("condition_name", [...steps])
```

```python
[
    let(has_more=check_for_records),
    loop("has_more", [
        let(batch=fetch_next_batch),
        let(_=process_batch),
        let(has_more=check_for_records),   # re-evaluate each iteration
    ]),
]
```

The condition binding must be updated inside the loop body, otherwise the loop does not
terminate.

---

### `until` — until a condition becomes truthy

`until` is the inverse of `loop`. It runs its body repeatedly until the condition
becomes truthy.

```python
until("condition_name", [...steps])
```

```python
[
    until("sync_complete", [
        let(_=wait_one_second),
        let(sync_complete=check_sync_status),
    ]),
]
```

---

### `repeat` — a controlled number of iterations

The count can be a literal integer, a binding name resolved at runtime, or a callable
that produces an integer.

```python
repeat(3, [...steps])                    # literal
repeat("config.max_retries", [...steps]) # binding name — resolved at runtime
repeat(compute_batch_count, [...steps])  # callable — called by runner
```

For retry logic with error handling, `attempt` is usually better. Use `repeat` for
things that genuinely need to happen a fixed number of times regardless of outcome.

---

## Composition — `parallel`

### `parallel` — concurrent branches

`parallel` runs branches concurrently using `ctx.executor`. Each branch receives a
snapshot of the current bindings at the fork point. Bindings do not survive the join —
use `state` to pass values out of a branch.

```python
parallel(
    [...branch_1_steps],
    [...branch_2_steps],
    on_error=Halt,        # any failure halts all — default
)

parallel(
    [...branch_1_steps],
    [...branch_2_steps],
    on_error=Continue,    # all branches run; errors collected and raised at join
)
```

`Halt` and `Continue` come from `pipio.fault`. Fault policies and error classification
are covered in the Resilience & Fault Tolerance reference.

Bindings produced inside a branch do not survive the join — they are local to the
branch. A common mistake is trying to read them after the `parallel` block:

```python
[
    let(config=read_config),
    parallel(
        [let(entity_schema=fetch_entity_schema)],
        [let(picklist_schema=fetch_picklist_schema)],
        on_error=Halt,
    ),
    # entity_schema and picklist_schema are NOT available here —
    # branch bindings do not survive the join.
    # Write to state inside branches if you need values after the join.
]
```

```python
def record_entity_result(state, entity, record_count):
    state.append("results", {"entity": entity, "records": record_count})

[
    parallel(
        [
            let(df=fetch_emissions),
            let(record_count=write_emissions),
            record_entity_result,       # writes to state — survives the join
        ],
        [
            let(df=fetch_facilities),
            let(record_count=write_facilities),
            record_entity_result,
        ],
        on_error=Continue,
    ),
    summarise,    # reads state.results — sees both entries
]
```

**The parallel rule:** Use `let()` for values you need within a branch. Use `state` for
values that need to survive the parallel join.

Branches run concurrently using whatever executor is on `Context`. In tests this is
typically `SequentialExecutor`. In production it is `ThreadedExecutor` or
`SparkExecutor`.

---

## Fault tolerance — `attempt`

### `attempt` — step-level recovery

`attempt` wraps a single step with an `otherwise` clause. If the step raises,
`otherwise` handles it.

**Fallback to a step:**

```python
attempt(
    let(df=fetch_from_primary),
    otherwise=let(df=fetch_from_fallback),
)
```

**Raise a specific error class:**

```python
attempt(
    let(df=fetch_data),
    otherwise=NonRecoverableError,
)
```

**Raise with a binding-resolved message:**

```python
attempt(
    let(df=fetch_data),
    otherwise=NonRecoverableError("fetch failed for {entity}"),
)
```

**Multi-branch recovery using `when`:**

This is the only case where `when` receives exception classes as conditions.
Error classes (`RetryableError`, `RateLimitError`, `NotFoundError`,
`NonRecoverableError`) come from `pipio.errors`. Fault policies and error
classification are covered in the Resilience & Fault Tolerance reference.

```python
attempt(
    let(df=fetch_data),
    otherwise=when(
        (RateLimitError,       [let(_=wait_and_requeue)]),
        (NotFoundError,        [let(df=load_from_cache)]),
        (NonRecoverableError,  [throw(PipelineError("{entity} unrecoverable"))]),
    ),
)
```

---

## Behavior — `use`

### `use` — attach behaviors to a step or block

`use` wraps a step or block with one or more `WrapHandler` behaviors. Behaviors run
before, around, and after the step without changing the pipeline's logical structure.
Behaviors come from `pipio.behaviors`.

```python
use(behavior, step)
use(behavior, [...steps])
use([behavior1, behavior2], step)       # multiple — innermost first
use([behavior1, behavior2], [...steps])
```

```python
[
    use(timeout(30), let(df=fetch_data)),
]

[
    use([timeout(120), trace("enrichment")], [
        let(enriched_df=transform("raw_df", join_lookups, add_audit_metadata)),
    ]),
]
```

`timeout(120)` wraps `trace("enrichment")` which wraps the steps. If the timeout fires,
the trace still records the failure.

| Behavior | What it does |
|---|---|
| `timeout(seconds)` | Raises if the step exceeds the time limit |
| `trace(name)` | Records start, end, duration, and outcome to the run recorder |
| `throttle(rate)` | Limits calls per second |
| `circuit_breaker(threshold)` | Opens after `threshold` consecutive failures |

---

## Observability — `log`, `warn`, `error`, `measure`

### `log`, `warn`, `error` — emit messages at runtime

All three resolve `{binding_name}` placeholders from current bindings at runtime.
Nested attribute access like `{config.version}` is supported.

```python
log("message with {binding} and {other.attr}")    # INFO
warn("unexpected value: {value}")                  # WARNING
error("failed to process {entity}")               # ERROR
```

```python
[
    let(config=read_config),
    log("Starting ingest for {config.entity} — version {config.version}"),
    let(df=load_data),
    warn("large batch — {df.count} rows may exceed memory limits"),
    let(_=write_output),
]
```

Any log primitive inside an `attempt` `otherwise` branch is automatically emitted at
ERROR level, regardless of which variant you use.

```python
attempt(
    let(df=fetch_data),
    otherwise=[
        log("fetch failed for {entity} — falling back"),   # emitted as ERROR
        let(df=load_from_cache),
    ],
)
```

---

### `measure` — time a block of steps

`measure` records wall-clock duration and writes it to the run recorder if one is
configured. It surfaces in `describe()` output.

```python
measure("label", [...steps])
```

```python
[
    measure("fetch", [
        let(pages=fetch_all_pages),
        let(df=parse_pages),
    ]),
    measure("enrich", [
        let(enriched_df=transform("raw_df", join_lookups, add_audit_metadata)),
    ]),
]
```

`measure` blocks can be nested.

---

## Terminal — `result`, `return_`

### `result` — declare pipeline outputs

`result` is a write-once state namespace — the pipeline's declared contract with its
caller. It shares the same underlying concept as `state` (a run-wide KV namespace) with
one difference: write policy. `state` accumulates freely across the run; `result` is
written once per key, at pipeline level only, and returned directly from `run()`.

`state` is how the pipeline talks to itself. `result` is how it talks to the caller.

| | `state` | `result` |
|---|---|---|
| Scope | Run-wide | Run-wide |
| Write | Many times, anywhere | Once, pipeline level only |
| Read | Step functions, pipeline expressions | Step functions (read-only), pipeline expressions |
| Returned from `run()` | On `summary.state` | As `results` directly |
| Purpose | Accumulation | Declared contract with caller |

**Writing to `result`:**

```python
result("key", ref("x"))      # from a binding — explicit key name
result("key", state("x"))    # from state — explicit key name
result("key", "x")           # shorthand: string source = binding named "x"
result("key", step_fn)       # call step_fn (with injection), write return value
result(ref("x"))             # shorthand: key name inferred from ref → result["x"]
result(state("x"))           # shorthand: key name inferred from state key → result["x"]
result({"key": "binding"})   # dict form — declare multiple outputs with custom key names
result(("key", "binding"))   # tuple form — single pair; or pass multiple tuples
```

All write forms are pipeline-level only. Step functions cannot write to `result`.

**Dict and tuple forms — multiple outputs with custom key names:**

Use the dict or tuple forms to declare several outputs in one call, or when the
output key name differs from the binding name.

```python
result({
    "df":    "enriched_df",
    "count": "record_count",
})

result(
    ("df",    "enriched_df"),
    ("count", "record_count"),
)
```

Both are equivalent. Use whichever reads more naturally at the call site.

**`result("key", step_fn)` — write via function call:**

Calls `step_fn` with the usual argument injection. Writes the return value to
`result["key"]`. Does not create a binding — `"key"` is not available to subsequent
steps via injection. Readable back via `result("key")` because `result` is its own
readable namespace.

```python
[
    let(enriched_df=transform("raw_df", join_lookups, add_audit_metadata)),
    result("df", ref("enriched_df")),           # from binding, renamed
    result("count", write_enriched),            # call fn, write return value
    result(state("entity_results")),            # from state, key inferred
]
```

**Reading from `result`:**

```python
result("x")    # reads result["x"] — unambiguous: single string arg always reads
```

Readable in pipeline expressions and injected into step functions as a read-only
parameter. A step function that declares `result` as a parameter receives the current
result namespace and may read from it but not write to it.

```python
def log_outcome(result, entity):
    count = result("record_count")
    print(f"{entity}: {count} records written")
```

**Immutability:**

A second write to the same key raises at plan time where detectable, runtime otherwise.
`result` is not an accumulator — each key represents a single declared output.

**`result` does not stop execution.** Use `return_` if you need to stop and declare
outputs at the same time.

```python
[
    let(enriched_df=transform("raw_df", join_lookups, add_audit_metadata)),
    result("count", write_enriched),
    let(_=notify_downstream),    # still runs — result does not stop execution
]
```

**Not every pipeline needs `result`.** Sub-pipelines that write to `state` or produce
only side effects can omit it entirely.

---

### `return_` — stop execution and exit current scope

`return_` stops execution and exits the current scope. It can optionally declare outputs
at the same time — `return_("x")` is shorthand for `result("x", ref("x")); return_()`.

```python
return_()                               # exit without declaring outputs
return_("binding1", "binding2", ...)    # declare outputs from bindings and exit
return_({"output_key": "binding_name"}) # exit with custom key name
```

`return_` is scope-aware:

| Where | Behaviour |
|---|---|
| Pipeline level | Exits the pipeline entirely |
| Inside `each` | Acts as `break` — exits the loop, outer pipeline continues |
| Inside `when` | Exits the branch, outer pipeline continues |
| Inside `each` in `transform` | Exits the inner `each` only, chain continues |

```python
# Early exit at pipeline level
[
    let(config=read_config),
    when(ref("config").skip_run, [
        warn("run disabled"),
        return_(),              # nothing below runs
    ]),
    let(df=load_data),
    let(_=write_output),
    return_("df"),              # declare output and exit
]

# break inside each
[
    each("pages", [
        let(parsed=parse_page),
        when("parsed.is_sentinel", [
            return_(),          # stops iterating; outer pipeline continues
        ]),
        let(_=write_page),
    ]),
    let(_=finalise),            # still runs
]

# Inside when — exits the branch, outer pipeline continues
[
    when("condition", [
        let(df=load_special),
        return_("df"),          # exits the when branch; outer pipeline continues
    ]),
    let(_=standard_path),       # this still runs if condition was false
]
```

**How this differs from Python:** `return` inside a Python `for` loop exits the entire
function — the loop is not a scope boundary. In pipio, `each` *is* a scope boundary.
`return_` inside it exits the `each`, not the pipeline. `when` behaves as Python `if`
does — `return_` exits the branch and the outer pipeline continues.

---

## Worked example

A complete pipeline using the full primitive surface:

```python
from pipio import (
    let, transform, call, each, item,
    when, skip_if, parallel, attempt,
    use, log, warn, measure,
    result, return_, mutate,
    ref, throw, state,
)
from pipio.run import Context, run
from pipio.behaviors import timeout, trace
from pipio.errors import NotFoundError, NonRecoverableError
from pipio.fault import Halt, Continue

def record_entity_result(state, entity, record_count):
    state.append("results", {"entity": entity, "records": record_count})

pipeline = [

    # ── Config and early exit ─────────────────────────────────────────
    let(config=read_config),
    log("Starting pipeline for {config.entity}"),

    when(ref("config").skip_run, [
        warn("run disabled — {config.skip_reason}"),
        return_(),
    ]),

    # ── Fetch schemas concurrently ────────────────────────────────────
    measure("fetch-schemas", [
        parallel(
            [let(entity_schema=fetch_entity_schema)],
            [let(picklist_schema=fetch_picklist_schema)],
            on_error=Halt,
        ),
    ]),

    # ── Load raw data with timeout and fallback ───────────────────────
    attempt(
        use(timeout(60), let(raw_df=load_primary_df)),
        otherwise=when(
            (NotFoundError, [
                warn("primary load failed — falling back for {config.entity}"),
                let(raw_df=load_from_cache),
            ]),
            (NonRecoverableError, [
                throw(PipelineError("load failed: {config.entity}")),
            ]),
        ),
    ),

    # ── Guard: nothing to process ─────────────────────────────────────
    when(ref("raw_df").isEmpty(), [
        warn("no records for {config.entity}"),
        return_(),
    ]),

    # ── Stamp load time onto the raw df before enrichment ────────────
    mutate(ref("raw_df").loaded_at, get_current_timestamp),

    # ── Transform ─────────────────────────────────────────────────────
    measure("enrich", [
        let(enriched_df=transform("raw_df",
            join_lookups,
            resolve_multi_lookups,
            each(ref("picklist_schema").columns,
                call(decode_picklist, column_name=item()),
            ),
            when("config.expand_custom_dimensions",
                expand_custom_dimensions,
            ),
            when(
                (ref("config").apply_user_transform) & (ref("raw_df").count() > 0),
                apply_user_transform,
            ),
            add_audit_metadata,
            apply_column_mappings,
            skip_if("config.skip_validation", validate_schema),
        )),
    ]),

    # ── Write ─────────────────────────────────────────────────────────
    log("Writing {enriched_df.count} rows for {config.entity}"),
    use(trace("write"), let(record_count=write_enriched)),
    record_entity_result,

    result("enriched_df", ref("enriched_df")),
    result("record_count", ref("record_count")),
]

ctx = Context(
    entity="msdyn_emission",
    connection=OAuthConnection(...),
    base_path="/mnt/raw",
)

summary, results = run(pipeline, ctx)
```

---

## Quick reference

| Primitive | Signature | What it does |
|---|---|---|
| `let` | `let(name=fn, ...)` | Introduce a value — call fn, bind result to name |
| `ref` | `ref("name").attr` / `[i]` / `== x` / `& \|` | Read from a binding — attribute, index, predicate |
| `ref.set` | `ref("name").attr.set(fn)` / `[key].set(fn)` | Write to a path on an existing binding |
| `mutate` | `mutate(ref("name").attr, fn)` | Write into a binding — deliberate impurity |
| `state` | `state.key` / `state.append(k, v)` | Mutable run accumulator; injected by name |
| `state()` | `state("key")` / `state("key") > 0` | Read accumulator in pipeline expressions; bypasses bindings |
| `each` | `each(source, [...steps])` | Iterate; scope boundary for `return_` |
| `item()` | `item()` / `item().attr` | Current iteration value — injected or via `call` |
| `i()` | `i()` | Current iteration index — injected or via `call` |
| `when` | `when(cond, [...], otherwise=[...])` | Conditional branch; not a scope boundary |
| `skip_if` | `skip_if(cond, step)` | Skip step if condition is true |
| `throw` | `throw(ErrorClass("msg {binding}"))` | Raise inside `when` branch |
| `transform` | `transform(source, *steps)` | Thread a value through a chain; threaded value is first arg |
| `call` | `call(fn, **kwargs)` | Fix kwargs at definition time; threaded value still first |
| `loop` | `loop(cond, [...steps])` | Repeat while condition truthy |
| `until` | `until(cond, [...steps])` | Repeat until condition truthy |
| `repeat` | `repeat(n_or_name_or_fn, [...steps])` | Repeat n times; n can be int, binding name, or callable |
| `parallel` | `parallel([...], [...], on_error=Halt)` | Concurrent branches; bindings branch-local |
| `attempt` | `attempt(step, otherwise=...)` | Step-level error recovery |
| `use` | `use(behavior, step_or_block)` | Attach WrapHandler behaviors |
| `log` | `log("text {binding}")` | INFO message |
| `warn` | `warn("text {binding}")` | WARNING message |
| `error` | `error("text {binding}")` | ERROR message |
| `measure` | `measure("label", [...steps])` | Time a block of steps |
| `result` | `result("key", ref("x"))` / `result("key", step_fn)` / `result({"k": "b"})` / `result("x")` | Write to result namespace (pipeline level); read from it (single arg) |
| `return_` | `return_()` / `return_("name", ...)` | Stop execution; exit current scope |
| `run()` | `summary, results = run(pipeline, ctx)` | Execute pipeline; returns `RunSummary` and declared outputs |
| `PipelineError` | `except PipelineError as e: e.summary; e.cause` | Fatal run failure; carries partial `RunSummary` |

---

## Imports

```python
from pipio import (
    let, transform, call,
    each, item, i,
    when, skip_if,
    loop, until, repeat,
    parallel,
    attempt,
    use,
    log, warn, error, measure,
    result, return_,
    mutate,
    ref, throw, state,
)
from pipio.run import Context, run, validate, describe, RunSummary
from pipio.errors import (
    PipelineError,
    RetryableError, RateLimitError, NotFoundError, NonRecoverableError,
)
from pipio.behaviors import timeout, trace, throttle, circuit_breaker
from pipio.fault import Halt, Continue
```

`ref`, `throw`, and `state` are re-exported from `pipio` (via `__init__.py`). `ref` is
needed whenever you access attributes, index into a value, or build a comparison
predicate. `throw` is used paired with `when` to raise named exceptions from data
conditions. `state` is used to read from the run accumulator directly in pipeline
expressions. `RunSummary` and `PipelineError` are imported from `pipio.run` and
`pipio.errors` respectively — `RunSummary` is the type returned as `summary` from
`run()`; `PipelineError` is raised on fatal run failure and carries a partial
`RunSummary` on `e.summary`.

---

## Version History

This section records API changes across reference versions. It exists for developers
upgrading from older code, not for new development. All current API is documented above.

---

### v3.3 (current)

- `run()` now returns two values: `summary, results = run(pipeline, ctx)`.
  `summary` is a `RunSummary` dataclass carrying status, duration, steps, errors,
  manifest, and a frozen snapshot of state on `summary.state`.
  `results` is the declared-output namespace — what the pipeline wrote via `result(...)`.
- Fatal errors raise `PipelineError`. The exception carries a partial `RunSummary` on
  `e.summary` and the original cause on `e.cause`.
- `result()` redesigned as a write-once, read-anywhere namespace. New write forms:
  `result("key", ref("x"))`, `result("key", step_fn)`, `result(ref("x"))`, etc.
  See the `result` section for the full model.
- `Context` lazy callables documented: field values may be callables, resolved at first
  injection. Covers environments where parameters are not available at import time
  (e.g. MS Fabric notebook parameters).
- Strategies documented in the `Context` section with a pointer to the Strategies
  reference.
- `RunSummary` and `PipelineError` added to imports (`pipio.run` and `pipio.errors`).

---

### v3.1

- `state()` expanded: added "As an `each` source" example, "Why not `ref("state")`"
  explanation, `state()` reads / step functions write note, and `state.snapshot()`
  note.
- `result` dict and tuple forms documented:
  `result({"df": "enriched_df"})` and `result(("df", "enriched_df"), ...)`.
- `return_` body examples expanded: `return_("df")` declare-output-and-exit example
  and "Inside `when`" example added.
- `ParallelStateConflict` guidance expanded with named-key example
  (`state.emission_result`, `state.facility_result`).

---

### v3

- `RunContext` renamed to `Context`. Import path changed:
  `from pipio.run import Context, run, validate, describe`.
- `ref`, `throw`, `state` moved from `pipio.core` into `pipio`:
  `from pipio import ..., ref, throw, state`.
- "How to write a step function" section added.
- "A first pipeline" walkthrough added.
- Document reorganised into named sections: Bindings / Iteration / Conditional /
  Transform / Control flow / Composition / Fault tolerance / Behavior / Observability /
  Terminal.

---

### v2

- Used `RunContext` (now `Context`).
- Import path: `from pipio.core import ref, throw, state, RunContext, State`.
  Now: `from pipio import ref, throw, state` + `from pipio.run import Context`.
- `result` took positional binding names directly:
  `result("enriched_df", "record_count")`. Superseded by the v3.3 write/read model.
- `state` accumulation used `state.results.append({...})` style in examples
  (direct attribute access then list-append on that attribute).
  Now use `state.append("results", {...})`.
- `state` was a standalone top-level section positioned after `parallel`.
  Now grouped under Bindings.
