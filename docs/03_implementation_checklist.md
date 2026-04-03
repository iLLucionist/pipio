# pipio — Implementation Checklist
*Every node and primitive. Full code for each. Check off items as you implement.*
*GT row numbers reference `00_ground_tables.md`. Mark GT coverage tables `✓ done` as you complete each section.*

## Phase Test Checklist

Use this section to track whether each implementation phase also has the tests needed to prove it.

| Phase | Code done | Tests done | What to prove |
|---|---|---|---|
| N1 | [x] | [x] | Exceptions, fault types, `WrapHandler`, behavior factory stubs, exports |
| N2 | [x] | [x] | `Ref`/`StateRead` path building, predicates, combinators, hashes, `.set()` |
| N3 | [x] | [x] | `Binding`, `BindingBlock`, `SideEffect`, `Mutate` shapes |
| N4 | [x] | [x] | `Each`, `CurrentItem`, `CurrentIndex`, `item().attr` sentinel path |
| N5 | [x] | [x] | `WhenClause`, `When`, `SkipIf`, `Throw` shapes |
| N6 | [x] | [x] | `BoundFn`, `Transform`, sorted kwargs |
| N7 | [x] | [x] | `Loop`, `Until`, `Repeat` shapes |
| N8 | [x] | [x] | `Parallel` branch tuple storage and `on_error` policy |
| N9 | [x] | [x] | `Attempt`, `Wrap`, nested wrap order |
| N10 | [x] | [x] | `Log`, `Measure` shapes |
| N11 | [x] | [x] | `ResultWrite`, `ResultRead`, `Result`, `Return` shapes |
| N12 | [x] | [x] | `State`, `FrozenState`, snapshot behaviour |
| N13 | [x] | [x] | `Node` union and node-package exports |
| P1 | [x] | [x] | `ref`, `state` constructors and v3.3 examples |
| P2 | [x] | [x] | `let`, `mutate` constructors, variants, errors |
| P3 | [x] | [x] | `each`, `item`, `i` constructors |
| P4 | [x] | [x] | `when`, `skip_if`, `throw` variants |
| P5 | [x] | [x] | `transform`, `call` variants |
| P6 | [x] | [x] | `loop`, `until`, `repeat` variants |
| P7 | [x] | [x] | `parallel` variants |
| P8 | [x] | [x] | `attempt`, `use` variants |
| P9 | [x] | [x] | `log`, `warn`, `error`, `measure` |
| P10 | [x] | [x] | `result`, `return_` overloads and invalid forms |
| P11 | [x] | [x] | `Context`, `RunSummary`, `run`/`validate`/`describe` stubs |
| P12 | [x] | [x] | Public import wiring for all implemented modules |

---

# Part 1 — Nodes

---

## `Ref` — `nodes/ref.py` *(GT-1 row 45)* *(GT-1 row 45)*

```python
@dataclass(frozen=True)
class Ref:
    name: str
    path: tuple[str | int, ...] = ()

    def __getattr__(self, key: str) -> "Ref":
        if key.startswith("_"):
            raise AttributeError(key)
        return Ref(self.name, self.path + (key,))

    def __getitem__(self, key: str | int) -> "Ref":
        return Ref(self.name, self.path + (key,))

    def __eq__(self, other) -> "Predicate":        # type: ignore[override]
        return Predicate(self, "==", other)

    def __ne__(self, other) -> "Predicate":        # type: ignore[override]
        return Predicate(self, "!=", other)

    def __lt__(self, other) -> "Predicate":
        return Predicate(self, "<", other)

    def __le__(self, other) -> "Predicate":
        return Predicate(self, "<=", other)

    def __gt__(self, other) -> "Predicate":
        return Predicate(self, ">", other)

    def __ge__(self, other) -> "Predicate":
        return Predicate(self, ">=", other)

    def __and__(self, other) -> "BinaryPredicate":
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> "BinaryPredicate":
        return BinaryPredicate(self, "|", other)

    def __hash__(self) -> int:
        return hash((self.name, self.path))

    def set(self, fn) -> "Mutate":
        from pipio.nodes.core import Mutate
        return Mutate(target=self, fn=fn)
```

**Usage:**
```python
r = Ref("config")
r.entity                   # Ref("config", ("entity",))
r.flags.send_alerts        # Ref("config", ("flags", "send_alerts"))
r[0]                       # Ref("config", (0,))
r["key"]                   # Ref("config", ("key",))
r > 0                      # Predicate(Ref("config"), ">", 0)
r == "active"              # Predicate(Ref("config"), "==", "active")
r & Ref("y")               # BinaryPredicate(Ref("config"), "&", Ref("y"))
r | Ref("y")               # BinaryPredicate(Ref("config"), "|", Ref("y"))
r.status.set(fn)           # Mutate(Ref("config", ("status",)), fn)
r["active"].set(fn)        # Mutate(Ref("config", ("active",)), fn)
r.a.b.set(fn)              # Mutate(Ref("config", ("a", "b")), fn)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `__getattr__` — chains path, guards `key.startswith("_")`
- [ ] `__getitem__` — chains path for index/dict access
- [ ] `__eq__` → `Predicate(op="==")`
- [ ] `__ne__` → `Predicate(op="!=")`
- [ ] `__lt__` → `Predicate(op="<")`
- [ ] `__le__` → `Predicate(op="<=")`
- [ ] `__gt__` → `Predicate(op=">")`
- [ ] `__ge__` → `Predicate(op=">=")`
- [ ] `__and__` → `BinaryPredicate(op="&")`
- [ ] `__or__` → `BinaryPredicate(op="|")`
- [ ] `__hash__` — explicit, uses `hash((self.name, self.path))`
- [ ] `set(fn)` — imports `Mutate` inside method body, returns `Mutate(target=self, fn=fn)`

---

## `RefSet` — `nodes/ref.py` *(GT-1 row 46)*

```python
@dataclass(frozen=True)
class RefSet:
    target: Ref
    fn: Any
```

**Usage:**
```python
RefSet(target=Ref("config", ("active",)), fn=lambda: True)
# produced by: ref("config")["active"].set(lambda: True)
# runner treats RefSet identically to Mutate
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `target: Ref`, `fn: Any`
- [ ] same semantics as `Mutate` at runtime — runner treats them identically

---

## `Predicate` — `nodes/ref.py` *(GT-1 row 47)*

```python
@dataclass(frozen=True)
class Predicate:
    ref: Any   # Ref | StateRead
    op: str    # "==" | "!=" | "<" | "<=" | ">" | ">="
    value: Any

    def __and__(self, other) -> "BinaryPredicate":
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> "BinaryPredicate":
        return BinaryPredicate(self, "|", other)

    def __hash__(self) -> int:
        return hash((self.ref, self.op))   # value excluded — may not be hashable
```

**Usage:**
```python
p = Predicate(Ref("count"), ">", 0)
p & Predicate(Ref("status"), "==", "active")   # BinaryPredicate
p | Predicate(Ref("mode"), "==", "full")        # BinaryPredicate
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `ref: Any`, `op: str`, `value: Any`
- [ ] `__and__` → `BinaryPredicate(self, "&", other)`
- [ ] `__or__` → `BinaryPredicate(self, "|", other)`
- [ ] `__hash__` — explicit, excludes `value`

---

## `BinaryPredicate` — `nodes/ref.py` *(GT-1 row 48)*

```python
@dataclass(frozen=True)
class BinaryPredicate:
    left: Any    # Ref | Predicate | BinaryPredicate | StateRead
    op: str      # "&" | "|"
    right: Any   # Ref | Predicate | BinaryPredicate | StateRead

    def __and__(self, other) -> "BinaryPredicate":
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> "BinaryPredicate":
        return BinaryPredicate(self, "|", other)
```

**Usage:**
```python
bp = BinaryPredicate(Ref("x") > 0, "&", Ref("y") == "active")
bp & (Ref("z") != "skip")     # BinaryPredicate(bp, "&", Predicate(...))
bp | (Ref("mode") == "full")  # BinaryPredicate(bp, "|", Predicate(...))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `left: Any`, `op: str`, `right: Any`
- [ ] `__and__` → `BinaryPredicate(self, "&", other)` — enables chaining
- [ ] `__or__` → `BinaryPredicate(self, "|", other)`

---

## `StateRead` — `nodes/ref.py` *(GT-1 row 49)*

```python
@dataclass(frozen=True)
class StateRead:
    key: str
    path: tuple[str | int, ...] = ()

    def __getattr__(self, key: str) -> "StateRead":
        if key.startswith("_"):
            raise AttributeError(key)
        return StateRead(self.key, self.path + (key,))

    def __getitem__(self, key: str | int) -> "StateRead":
        return StateRead(self.key, self.path + (key,))

    def __eq__(self, other) -> Predicate:        # type: ignore[override]
        return Predicate(self, "==", other)

    def __ne__(self, other) -> Predicate:        # type: ignore[override]
        return Predicate(self, "!=", other)

    def __lt__(self, other) -> Predicate:
        return Predicate(self, "<", other)

    def __le__(self, other) -> Predicate:
        return Predicate(self, "<=", other)

    def __gt__(self, other) -> Predicate:
        return Predicate(self, ">", other)

    def __ge__(self, other) -> Predicate:
        return Predicate(self, ">=", other)

    def __and__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "|", other)

    def __hash__(self) -> int:
        return hash((self.key, self.path))

    # No .set() — StateRead is read-only in pipeline expressions
```

**Usage:**
```python
s = StateRead("has_more")
s.count                     # StateRead("has_more", ("count",))
s[0]                        # StateRead("has_more", (0,))
s > 0                       # Predicate(StateRead("has_more"), ">", 0)
s & StateRead("is_active")  # BinaryPredicate(...)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `key: str`, `path: tuple[str | int, ...]`
- [ ] `__getattr__` — chains path, guards `_` prefix
- [ ] `__getitem__` — chains path
- [ ] all six comparison operators → `Predicate`
- [ ] `__and__`, `__or__` → `BinaryPredicate`
- [ ] `__hash__` — explicit
- [ ] no `.set()` method — read-only

---

## `Binding` — `nodes/core.py` *(GT-1 row 50)*

```python
@dataclass(frozen=True)
class Binding:
    name: str
    fn: Any
```

**Usage:**
```python
Binding(name="df", fn=load_dataframe)
# runner: calls load_dataframe(**injected), binds result to "df"
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `name: str`, `fn: Any`

---

## `BindingBlock` — `nodes/core.py` *(GT-1 row 51)*

```python
@dataclass(frozen=True)
class BindingBlock:
    bindings: tuple[Binding, ...]
```

**Usage:**
```python
BindingBlock(bindings=(
    Binding("config", read_config),
    Binding("df", load_dataframe),
))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `bindings: tuple[Binding, ...]` — preserves insertion order

---

## `SideEffect` — `nodes/core.py` *(GT-1 row 52)*

```python
@dataclass(frozen=True)
class SideEffect:
    fn: Any
```

**Usage:**
```python
SideEffect(fn=write_checkpoint)
# runner: calls write_checkpoint(**injected), discards return value
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `fn: Any`
- [ ] no binding produced — return value discarded

---

## `Mutate` — `nodes/core.py` *(GT-1 row 53)*

```python
@dataclass(frozen=True)
class Mutate:
    target: Ref
    fn: Any
```

**Usage:**
```python
Mutate(target=Ref("entity", ("display_name",)), fn=compute_display_name)
# mutate(ref("entity").display_name, fn) produces this
# ref("entity").display_name.set(fn) produces the same node
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `target: Ref` (always has non-empty `path`), `fn: Any`
- [ ] `mutate(ref("x").attr, fn)` and `ref("x").attr.set(fn)` produce identical nodes

---

## `Each` — `nodes/core.py` *(GT-1 row 54)*

```python
@dataclass(frozen=True)
class Each:
    source: Any   # str | Ref | StateRead
    steps: tuple
```

**Usage:**
```python
Each(source="entity_schemas", steps=(
    Binding("pages", fetch_pages),
    Binding("df", parse_pages),
    SideEffect(write_raw),
))
Each(source=Ref("config", ("entities",)), steps=(...))
Each(source=StateRead("pending_items"), steps=(...))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `source: Any`, `steps: tuple`
- [ ] scope boundary — bindings inside do not leak out (runner concern)
- [ ] `return_` inside acts as `break` (runner concern)

---

## `CurrentItem` — `nodes/core.py` *(GT-1 row 55)*

```python
@dataclass(frozen=True)
class CurrentItem:
    pass

    def __getattr__(self, key: str) -> "Ref":
        if key.startswith("_"):
            raise AttributeError(key)
        from pipio.nodes.ref import Ref
        return Ref("__item__", (key,))
```

**Usage:**
```python
CurrentItem()                # item()
CurrentItem().source         # Ref("__item__", ("source",))
CurrentItem().target         # Ref("__item__", ("target",))
# used inside call():
call(rename_column, from_=item().source, to=item().target)
```

**Checklist:**
- [ ] `frozen=True` dataclass, no fields
- [ ] `__getattr__` — returns `Ref("__item__", (key,))` for attribute access on current item
- [ ] `__getattr__` guards `_` prefix

---

## `CurrentIndex` — `nodes/core.py` *(GT-1 row 56)*

```python
@dataclass(frozen=True)
class CurrentIndex:
    pass
```

**Usage:**
```python
CurrentIndex()   # i()
call(process_page, page_number=i())
```

**Checklist:**
- [ ] `frozen=True` dataclass, no fields
- [ ] no `__getattr__` — index is always scalar

---

## `WhenClause` — `nodes/core.py` *(GT-1 row 57)*

```python
@dataclass(frozen=True)
class WhenClause:
    condition: Any   # str | Ref | Predicate | BinaryPredicate | StateRead | type
    steps: tuple
```

**Usage:**
```python
WhenClause(condition=Predicate(Ref("mode"), "==", "full"), steps=(Binding("df", full_load),))
WhenClause(condition=NotFoundError, steps=(Binding("df", load_from_cache),))  # inside attempt
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `condition: Any` — may be exception class when inside `attempt`
- [ ] `steps: tuple`

---

## `When` — `nodes/core.py` *(GT-1 row 58)*

```python
@dataclass(frozen=True)
class When:
    conditions: tuple[WhenClause, ...]
    otherwise: tuple | None = None
```

**Usage:**
```python
# Single condition
When(
    conditions=(WhenClause("initial_load", (Binding("df", full_load),)),),
    otherwise=(Binding("df", delta_load),),
)
# Multi-condition
When(conditions=(
    WhenClause(Predicate(Ref("mode"), "==", "full"),  (Binding("df", full_load),)),
    WhenClause(Predicate(Ref("mode"), "==", "delta"), (Binding("df", delta_load),)),
))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `conditions: tuple[WhenClause, ...]`
- [ ] `otherwise: tuple | None` — never a bare list
- [ ] not a scope boundary (runner concern)

---

## `SkipIf` — `nodes/core.py` *(GT-1 row 59)*

```python
@dataclass(frozen=True)
class SkipIf:
    condition: Any
    step: Any   # Node | tuple[Node, ...]
```

**Usage:**
```python
SkipIf(condition="config.skip_validation", step=SideEffect(validate_schema))
SkipIf(condition="dry_run", step=(Binding("df", load), SideEffect(write)))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `step` may be single node or tuple of nodes
- [ ] no `otherwise` field

---

## `Throw` — `nodes/core.py` *(GT-1 row 60)*

```python
@dataclass(frozen=True)
class Throw:
    error: Any   # Exception instance or class
```

**Usage:**
```python
Throw(error=NoRecordsError("{entity} returned no records"))
Throw(error=PipelineError)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `error` may be exception class or instance
- [ ] instance may carry `{binding}` message placeholders (resolved at runtime)

---

## `BoundFn` — `nodes/core.py` *(GT-1 row 61)*

```python
@dataclass(frozen=True)
class BoundFn:
    fn: Any
    kwargs: tuple[tuple[str, Any], ...]   # sorted key-value pairs
```

**Usage:**
```python
BoundFn(fn=decode_picklist, kwargs=(("column_name", "statecode"),))
BoundFn(fn=decode_picklist, kwargs=(("column_name", CurrentItem()),))
BoundFn(fn=rename_column, kwargs=(("from_", Ref("__item__", ("source",))), ("to", Ref("__item__", ("target",)))))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `kwargs` sorted tuple of pairs — ensures hashability
- [ ] threaded value still passed as first positional arg in `transform` (runner concern)

---

## `Transform` — `nodes/core.py` *(GT-1 row 62)*

```python
@dataclass(frozen=True)
class Transform:
    source: Any   # str | Callable
    steps: tuple  # Callable | BoundFn | Each | When
```

**Usage:**
```python
Transform(source="raw_df", steps=(join_lookups, add_audit_metadata))
Transform(source=load_primary_df, steps=(join_lookups, add_audit_metadata))
Transform(source="raw_df", steps=(
    join_lookups,
    BoundFn(decode_picklist, (("column_name", "statecode"),)),
    When(conditions=(WhenClause("expand_dims", (SideEffect(expand),)),)),
))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `source` is string or callable
- [ ] `steps` may contain callables, `BoundFn`, `Each`, `When`
- [ ] must be used inside `let` (convention — not enforced at construction)

---

## `Loop` — `nodes/core.py` *(GT-1 row 63)*

```python
@dataclass(frozen=True)
class Loop:
    condition: Any   # str | Ref | Predicate | BinaryPredicate | StateRead
    steps: tuple
```

**Usage:**
```python
Loop(condition="has_more", steps=(Binding("batch", fetch), SideEffect(process)))
Loop(condition=StateRead("has_more"), steps=(...))
Loop(condition=Predicate(Ref("count"), ">", 0), steps=(...))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `condition` accepts string, `Ref`, `Predicate`, `BinaryPredicate`, `StateRead`
- [ ] `steps: tuple`

---

## `Until` — `nodes/core.py` *(GT-1 row 64)*

```python
@dataclass(frozen=True)
class Until:
    condition: Any
    steps: tuple
```

**Usage:**
```python
Until(condition="sync_complete", steps=(SideEffect(wait), Binding("sync_complete", check)))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] same condition types as `Loop`
- [ ] `steps: tuple`

---

## `Repeat` — `nodes/core.py` *(GT-1 row 65)*

```python
@dataclass(frozen=True)
class Repeat:
    count: Any   # int | str | Callable
    steps: tuple
```

**Usage:**
```python
Repeat(count=3,                    steps=(SideEffect(ping),))
Repeat(count="config.max_retries", steps=(SideEffect(ping),))
Repeat(count=compute_batch_count,  steps=(SideEffect(ping),))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `count` stored as-is — int, str, or callable
- [ ] `steps: tuple`

---

## `Parallel` — `nodes/core.py` *(GT-1 row 66)*

```python
@dataclass(frozen=True)
class Parallel:
    branches: tuple[tuple, ...]
    on_error: type   # Halt | Continue
```

**Usage:**
```python
Parallel(
    branches=(
        (Binding("entity_schema", fetch_entity_schema),),
        (Binding("picklist_schema", fetch_picklist_schema),),
    ),
    on_error=Halt,
)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `branches: tuple[tuple, ...]` — each branch is a tuple
- [ ] `on_error` is `Halt` or `Continue`

---

## `Attempt` — `nodes/core.py` *(GT-1 row 67)*

```python
@dataclass(frozen=True)
class Attempt:
    step: Any
    otherwise: Any = None
```

**Usage:**
```python
Attempt(step=Binding("df", fetch_primary), otherwise=Binding("df", fetch_fallback))
Attempt(step=Binding("df", fetch), otherwise=NonRecoverableError)
Attempt(step=Binding("df", fetch), otherwise=NonRecoverableError("failed: {entity}"))
Attempt(
    step=Binding("df", fetch),
    otherwise=When(conditions=(
        WhenClause(NotFoundError,       (Binding("df", load_from_cache),)),
        WhenClause(NonRecoverableError, (Throw(PipelineError("{entity}")),)),
    )),
)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `otherwise` may be: Node, `When`, exception class, exception instance, `None`
- [ ] stored as-is — runner interprets type

---

## `Wrap` — `nodes/core.py` *(GT-1 row 68)*

```python
@dataclass(frozen=True)
class Wrap:
    handler: Any   # WrapHandler
    step: Any      # Node | tuple[Node, ...]
```

**Usage:**
```python
Wrap(handler=_Timeout(30), step=Binding("df", fetch))
# use([timeout(30), trace("fetch")], step) produces:
Wrap(handler=_Timeout(30), step=Wrap(handler=_Trace("fetch"), step=Binding("df", fetch)))
Wrap(handler=_Timeout(120), step=(Binding("df", transform_data), SideEffect(write)))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `step` may be single node or tuple (block)
- [ ] multiple behaviors nest `Wrap(outer, Wrap(inner, step))`

---

## `Log` — `nodes/core.py` *(GT-1 row 69)*

```python
@dataclass(frozen=True)
class Log:
    template: str
    level: str = "INFO"   # "INFO" | "WARNING" | "ERROR"
```

**Usage:**
```python
Log(template="Starting {config.entity}", level="INFO")
Log(template="large batch — {df.count} rows", level="WARNING")
Log(template="failed: {entity}", level="ERROR")
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `template: str` stored raw — `{binding}` and `{binding.attr}` resolved at runtime
- [ ] `level` defaults to `"INFO"`

---

## `Measure` — `nodes/core.py` *(GT-1 row 70)*

```python
@dataclass(frozen=True)
class Measure:
    label: str
    steps: tuple
```

**Usage:**
```python
Measure(label="fetch", steps=(Binding("pages", fetch_all), Binding("df", parse)))
Measure(label="pipeline", steps=(
    Measure(label="fetch", steps=(...)),
    Measure(label="enrich", steps=(...)),
))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `steps: tuple`
- [ ] nestable — `Measure` may contain other `Measure` nodes

---

## `ResultWrite` — `nodes/core.py` *(GT-1 row 71)*

```python
@dataclass(frozen=True)
class ResultWrite:
    key: str
    source: Any   # str | Ref | StateRead | Callable
```

**Usage:**
```python
ResultWrite(key="df",    source=Ref("enriched_df"))
ResultWrite(key="count", source=StateRead("record_count"))
ResultWrite(key="count", source="record_count")
ResultWrite(key="count", source=write_enriched)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `source` may be string, `Ref`, `StateRead`, or callable

---

## `ResultRead` — `nodes/core.py` *(GT-1 row 72)*

```python
@dataclass(frozen=True)
class ResultRead:
    key: str
```

**Usage:**
```python
ResultRead(key="record_count")
# reads from result namespace, not from bindings
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] reads from result namespace, not bindings

---

## `Result` — `nodes/core.py` *(GT-1 row 73)*

```python
@dataclass(frozen=True)
class Result:
    writes: tuple[ResultWrite, ...]
```

**Usage:**
```python
Result(writes=(
    ResultWrite("df",    Ref("enriched_df")),
    ResultWrite("count", Ref("record_count")),
))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `writes: tuple[ResultWrite, ...]`
- [ ] does NOT stop execution (runner concern)

---

## `Return` — `nodes/core.py` *(GT-1 row 74)*

```python
@dataclass(frozen=True)
class Return:
    outputs: Any = None   # None | tuple[str | dict, ...]
```

**Usage:**
```python
Return()                                   # outputs=None
Return(outputs=("df", "count"))
Return(outputs=({"out": "enriched_df"},))
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `outputs=None` → exit only
- [ ] `outputs=("df", "count")` → declare and exit
- [ ] `outputs=({"out": "binding"},)` → custom key name form

---

## `Node` union — `nodes/__init__.py` *(GT-1 row 75)*

```python
Node = (
    Binding | BindingBlock | SideEffect | Mutate
    | Each | CurrentItem | CurrentIndex
    | WhenClause | When | SkipIf | Throw
    | BoundFn | Transform
    | Loop | Until | Repeat
    | Parallel | Attempt | Wrap
    | Log | Measure
    | ResultWrite | ResultRead | Result | Return
    | Ref | RefSet | Predicate | BinaryPredicate | StateRead
)
```

**Checklist:**
- [ ] union of every concrete dataclass
- [ ] type hint only — no runtime behaviour
- [ ] defined after all imports

---

## `State` — `run.py` *(GT-1 row 30)*

```python
class State:
    def __init__(self):
        object.__setattr__(self, "_data", {})

    def __getattr__(self, key: str) -> Any:
        if key.startswith("_"):
            raise AttributeError(key)
        return self._data.get(key)

    def __setattr__(self, key: str, value: Any) -> None:
        if key.startswith("_"):
            object.__setattr__(self, key, value)
        else:
            self._data[key] = value

    def get(self, key: str, default=None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def update(self, key: str, fn) -> None:
        self._data[key] = fn(self._data.get(key))

    def append(self, key: str, value: Any) -> None:
        if key not in self._data:
            self._data[key] = []
        self._data[key].append(value)

    def increment(self, key: str, n: int = 1) -> None:
        self._data[key] = self._data.get(key, 0) + n

    def snapshot(self) -> "FrozenState":
        return FrozenState(self._data)
```

**Checklist:**
- [ ] `__getattr__` — attribute read, guards `_` prefix
- [ ] `__setattr__` — attribute write, guards `_` prefix
- [ ] `get(key, default)` — method style read
- [ ] `set(key, value)` — method style write
- [ ] `update(key, fn)` — atomic read-modify-write
- [ ] `append(key, value)` — atomic list append, parallel-safe
- [ ] `increment(key, n=1)` — atomic integer increment, parallel-safe
- [ ] `snapshot()` — returns `FrozenState`; runner calls, step functions never do

---

## `FrozenState` — `run.py` *(GT-1 row 31)*

```python
class FrozenState:
    def __init__(self, data: dict):
        object.__setattr__(self, "_data", dict(data))

    def __getattr__(self, key: str) -> Any:
        try:
            return self._data[key]
        except KeyError:
            raise AttributeError(key)

    def __setattr__(self, key: str, value: Any) -> None:
        raise AttributeError("FrozenState is immutable")

    def __getitem__(self, key: str) -> Any:
        return self._data[key]
```

**Checklist:**
- [ ] `__getattr__` — reads from internal dict
- [ ] `__setattr__` — always raises `AttributeError`
- [ ] `__getitem__` — dict access
- [ ] stores a copy of data (not a reference)

---

## `RunSummary` — `run.py` *(GT-1 row 29)*

```python
@dataclass(frozen=True)
class RunSummary:
    status: str = ""
    succeeded: bool = False
    duration: float = 0.0
    steps: tuple = ()
    errors: tuple = ()
    manifest: dict = field(default_factory=dict)
    state: Any = None   # FrozenState snapshot
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] `status`, `succeeded`, `duration`, `steps`, `errors`, `manifest`, `state` fields
- [ ] stub only — runner populates this

---

## `Context` — `run.py` *(GT-1 row 25)*

```python
@dataclass(frozen=True)
class Context:
    entity:        str      = ""
    entity_set:    str      = ""
    run_id:        str      = field(default_factory=lambda: str(uuid4()))
    utc:           datetime = field(default_factory=lambda: datetime.now(UTC))
    base_path:     str      = ""
    config_path:   str      = ""
    initial_load:  bool     = False
    toggles:       dict     = field(default_factory=dict)
    stages:        dict     = field(default_factory=dict)
    strategies:    dict     = field(default_factory=dict)
    state:         State    = field(default_factory=State)
```

**Checklist:**
- [ ] `frozen=True` dataclass
- [ ] all framework minimum fields present
- [ ] `strategies: dict` for named strategy instances
- [ ] `state: State` field
- [ ] field values may be callables — stored as-is (lazy resolution is runner concern)

---

# Part 2 — Primitives

---

## `ref` — `primitives/ref.py` *(GT-1 row 2)*

```python
def ref(name: str) -> Ref:
    return Ref(name=name, path=())
```

**Usage:**
```python
ref("config")                      # Ref("config", ())
ref("config").entity               # Ref("config", ("entity",))
ref("config").flags.send_alerts    # Ref("config", ("flags", "send_alerts"))
ref("pages")[0]                    # Ref("pages", (0,))
ref("config")["key"]               # Ref("config", ("key",))
ref("count") > 0                   # Predicate(Ref("count"), ">", 0)
ref("mode") == "full"              # Predicate(Ref("mode"), "==", "full")
ref("mode") != "dry_run"           # Predicate(...)
ref("x") & ref("y")               # BinaryPredicate(...)
ref("x") | ref("y")               # BinaryPredicate(...)
ref("entity").status.set(fn)       # Mutate(Ref("entity", ("status",)), fn)
ref("entity")[0].set(fn)           # Mutate(Ref("entity", (0,)), fn)
ref("entity").a.b.set(fn)          # Mutate(Ref("entity", ("a", "b")), fn)
```

**Checklist:**
- [ ] `ref("name")` → `Ref("name", ())`
- [ ] attribute chaining via `Ref.__getattr__`
- [ ] index/dict access via `Ref.__getitem__`
- [ ] all six comparison operators via `Ref` dunders
- [ ] `&` and `|` combinators via `Ref` dunders
- [ ] `.set(fn)` terminal write via `Ref.set`

---

## `state` — `primitives/ref.py` *(GT-1 row 4)*

```python
def state(key: str) -> StateRead:
    return StateRead(key=key, path=())
```

**Usage:**
```python
state("has_more")               # StateRead("has_more", ())
state("has_more").count         # StateRead("has_more", ("count",))
state("pending_items")[0]       # StateRead("pending_items", (0,))
state("total") > 0              # Predicate(StateRead("total"), ">", 0)
state("x") & state("y")        # BinaryPredicate(...)

each(state("pending_items"), [...])       # as each source
loop(state("has_more"), [...])            # as loop condition
when(state("error_count") > 0, [...])     # as when condition
```

**Checklist:**
- [ ] `state("key")` → `StateRead("key", ())`
- [ ] path chaining via `StateRead.__getattr__`
- [ ] index access via `StateRead.__getitem__`
- [ ] all six comparison operators
- [ ] `&` and `|` combinators
- [ ] no write form — read-only in pipeline expressions
- [ ] usable as `each` source, `loop`/`until` condition, `when` condition

---

## `let` — `primitives/core.py` *(GT-1 row 1)*

```python
def let(**kwargs) -> Binding | BindingBlock | SideEffect:
    if not kwargs:
        raise ValueError("let() requires at least one argument")
    if len(kwargs) == 1:
        (name, fn), = kwargs.items()
        if name == "_":
            return SideEffect(fn=fn)
        return Binding(name=name, fn=fn)
    return BindingBlock(
        bindings=tuple(Binding(name=k, fn=v) for k, v in kwargs.items())
    )
```

**Usage:**
```python
let(df=load_dataframe)                         # Binding("df", load_dataframe)
let(df=load_dataframe, config=read_config)     # BindingBlock(...)
let(_=write_output)                            # SideEffect(write_output)
```

**Checklist:**
- [ ] `let(name=fn)` → `Binding`
- [ ] `let(name=fn, name2=fn2)` → `BindingBlock`, preserves insertion order
- [ ] `let(_=fn)` → `SideEffect`
- [ ] `let()` → raises `ValueError`
- [ ] bare callable in pipeline list noted as runner-level normalisation

---

## `mutate` — `primitives/core.py` *(GT-1 row 3)*

```python
def mutate(target: Ref, fn) -> Mutate:
    return Mutate(target=target, fn=fn)
```

**Usage:**
```python
mutate(ref("entity").display_name, compute_display_name)
mutate(ref("entity")["key"], resolve_key)
mutate(ref("entity").a.b.c, update_nested)
# identical to ref("entity").display_name.set(compute_display_name)
```

**Checklist:**
- [ ] `mutate(ref("x").attr, fn)` → `Mutate`
- [ ] `mutate(ref("x")[key], fn)` → `Mutate`
- [ ] `mutate(ref("x").a.b.c, fn)` → `Mutate`
- [ ] produces same node as `ref("x").attr.set(fn)`

---

## `each` — `primitives/core.py` *(GT-1 row 5)*

```python
def each(source, steps: list) -> Each:
    return Each(source=source, steps=tuple(steps))
```

**Usage:**
```python
each("entity_schemas", [let(pages=fetch), let(df=parse), let(_=write)])
each(ref("config").entities, [let(df=load)])
each(state("pending_items"), [let(_=process)])
```

**Checklist:**
- [ ] string source → `Each`
- [ ] `Ref` source → `Each`
- [ ] `StateRead` source → `Each`
- [ ] `steps` list converted to `tuple`

---

## `item` — `primitives/core.py` *(GT-1 row 6)*

```python
def item() -> CurrentItem:
    return CurrentItem()
```

**Usage:**
```python
item()                                       # CurrentItem()
call(decode_picklist, column_name=item())    # CurrentItem in kwargs
call(rename_column, from_=item().source)     # Ref("__item__", ("source",)) in kwargs
```

**Checklist:**
- [ ] returns `CurrentItem()`
- [ ] `item().attr` supported via `CurrentItem.__getattr__`
- [ ] only meaningful inside `each`

---

## `i` — `primitives/core.py` *(GT-1 row 7)*

```python
def i() -> CurrentIndex:
    return CurrentIndex()
```

**Usage:**
```python
i()                                         # CurrentIndex()
call(process_page, page_number=i())         # CurrentIndex in kwargs
```

**Checklist:**
- [ ] returns `CurrentIndex()`
- [ ] only meaningful inside `each`

---

## `when` — `primitives/core.py` *(GT-1 row 8)*

```python
def when(*args, otherwise=None) -> When:
    otherwise_tuple = tuple(otherwise) if isinstance(otherwise, list) else otherwise

    if args and all(isinstance(a, tuple) and len(a) == 2 for a in args):
        clauses = tuple(
            WhenClause(
                condition=cond,
                steps=tuple(steps) if isinstance(steps, list) else (steps,),
            )
            for cond, steps in args
        )
        return When(conditions=clauses, otherwise=otherwise_tuple)

    condition = args[0]
    steps_raw = args[1] if len(args) > 1 else []
    steps = tuple(steps_raw) if isinstance(steps_raw, list) else (steps_raw,)
    return When(
        conditions=(WhenClause(condition=condition, steps=steps),),
        otherwise=otherwise_tuple,
    )
```

**Usage:**
```python
when("flag", [let(df=load)])
when("flag", [let(df=load)], otherwise=[let(df=delta)])
when(ref("count") > 0, [let(_=write)])
when(ref("x") & ref("y"), [let(_=process)])
when("flag", single_callable)                # inside transform — single step
when(
    (ref("mode") == "full",  [let(df=full_load)]),
    (ref("mode") == "delta", [let(df=delta_load)]),
    otherwise=[let(_=raise_unknown)],
)
when(                                        # inside attempt — exception conditions
    (NotFoundError,       [let(df=load_from_cache)]),
    (NonRecoverableError, [throw(PipelineError("{entity}"))]),
)
```

**Checklist:**
- [ ] Shape 1 — single condition, list steps
- [ ] Shape 1 — single condition with `otherwise`
- [ ] Shape 1 — `Predicate` condition
- [ ] Shape 1 — `BinaryPredicate` condition
- [ ] Shape 1 — single callable step (not list), for use inside `transform`
- [ ] Shape 2 — multi-condition tuple pairs, first match wins
- [ ] Shape 2 — exception class conditions (inside `attempt`)
- [ ] `otherwise` list → `tuple`
- [ ] each clause's `steps` → `tuple`

---

## `skip_if` — `primitives/core.py` *(GT-1 row 9)*

```python
def skip_if(condition, step) -> SkipIf:
    return SkipIf(
        condition=condition,
        step=tuple(step) if isinstance(step, list) else step,
    )
```

**Usage:**
```python
skip_if("config.skip_validation", validate_schema)
skip_if("dry_run", [let(df=load), let(_=write)])
```

**Checklist:**
- [ ] single step → `SkipIf`
- [ ] list of steps → `SkipIf` with tuple

---

## `throw` — `primitives/core.py` *(GT-1 row 10)*

```python
def throw(error) -> Throw:
    return Throw(error=error)
```

**Usage:**
```python
throw(NoRecordsError("{entity} returned no records"))
throw(PipelineError)
```

**Checklist:**
- [ ] exception instance → `Throw`
- [ ] exception class → `Throw`

---

## `transform` — `primitives/core.py` *(GT-1 row 11)*

```python
def transform(source, *steps) -> Transform:
    return Transform(source=source, steps=tuple(steps))
```

**Usage:**
```python
let(enriched_df=transform("raw_df", join_lookups, add_audit_metadata))
let(enriched_df=transform(load_primary_df, join_lookups))
let(enriched_df=transform("raw_df",
    join_lookups,
    call(decode_picklist, column_name="statecode"),
    when("expand_dims", expand),
    each("picklist_columns", [call(decode, column_name=item())]),
))
```

**Checklist:**
- [ ] Form 1 — string source
- [ ] Form 2 — callable source
- [ ] `steps` as tuple — may contain callables, `BoundFn`, `Each`, `When`
- [ ] always used inside `let` (convention — not enforced)

---

## `call` — `primitives/core.py` *(GT-1 row 12)*

```python
def call(fn, **kwargs) -> BoundFn:
    return BoundFn(fn=fn, kwargs=tuple(sorted(kwargs.items())))
```

**Usage:**
```python
call(decode_picklist, column_name="statecode")
call(decode_picklist, column_name=item())
call(rename_column, from_=item().source, to=item().target)
```

**Checklist:**
- [ ] `call(fn, kwarg=value)` → `BoundFn`
- [ ] `call(fn, kwarg=item())` → `BoundFn` with `CurrentItem`
- [ ] kwargs sorted → hashable

---

## `loop` — `primitives/core.py` *(GT-1 row 13)*

```python
def loop(condition, steps: list) -> Loop:
    return Loop(condition=condition, steps=tuple(steps))
```

**Usage:**
```python
loop("has_more", [let(batch=fetch), let(_=process), let(has_more=check)])
loop(state("has_more"), [...])
loop(ref("count") > 0, [...])
```

**Checklist:**
- [ ] string condition → `Loop`
- [ ] `StateRead` condition → `Loop`
- [ ] `Predicate` condition → `Loop`
- [ ] `steps` → `tuple`

---

## `until` — `primitives/core.py` *(GT-1 row 14)*

```python
def until(condition, steps: list) -> Until:
    return Until(condition=condition, steps=tuple(steps))
```

**Usage:**
```python
until("sync_complete", [let(_=wait), let(sync_complete=check)])
until(state("sync_complete"), [...])
```

**Checklist:**
- [ ] same condition types as `loop`
- [ ] `steps` → `tuple`

---

## `repeat` — `primitives/core.py` *(GT-1 row 15)*

```python
def repeat(count, steps: list) -> Repeat:
    return Repeat(count=count, steps=tuple(steps))
```

**Usage:**
```python
repeat(3, [let(_=ping)])
repeat("config.max_retries", [let(_=ping)])
repeat(compute_batch_count, [let(_=ping)])
```

**Checklist:**
- [ ] int count → `Repeat`
- [ ] string count → `Repeat`
- [ ] callable count → `Repeat`
- [ ] `steps` → `tuple`

---

## `parallel` — `primitives/core.py` *(GT-1 row 16)*

```python
def parallel(*branches, on_error=Halt) -> Parallel:
    return Parallel(
        branches=tuple(tuple(b) for b in branches),
        on_error=on_error,
    )
```

**Usage:**
```python
parallel(
    [let(entity_schema=fetch_entity_schema)],
    [let(picklist_schema=fetch_picklist_schema)],
    on_error=Halt,
)
parallel(
    [let(df=fetch_emissions), let(count=write_emissions), record_entity_result],
    [let(df=fetch_facilities), let(count=write_facilities), record_entity_result],
    on_error=Continue,
)
```

**Checklist:**
- [ ] each branch list → `tuple`
- [ ] `branches` → `tuple[tuple, ...]`
- [ ] `on_error` defaults to `Halt`
- [ ] `on_error=Continue` accepted

---

## `attempt` — `primitives/core.py` *(GT-1 row 17)*

```python
def attempt(step, otherwise=None) -> Attempt:
    return Attempt(step=step, otherwise=otherwise)
```

**Usage:**
```python
attempt(let(df=fetch_primary), otherwise=let(df=fetch_fallback))
attempt(let(df=fetch), otherwise=NonRecoverableError)
attempt(let(df=fetch), otherwise=NonRecoverableError("failed: {entity}"))
attempt(
    let(df=fetch),
    otherwise=when(
        (NotFoundError,       [let(df=load_from_cache)]),
        (NonRecoverableError, [throw(PipelineError("{entity}"))]),
    ),
)
```

**Checklist:**
- [ ] `otherwise` as step node → `Attempt`
- [ ] `otherwise` as exception class → `Attempt`
- [ ] `otherwise` as exception instance → `Attempt`
- [ ] `otherwise` as `When` node → `Attempt`
- [ ] `otherwise` stored as-is

---

## `use` — `primitives/core.py` *(GT-1 row 18)*

```python
def use(behaviors, step) -> Wrap:
    if not isinstance(behaviors, (list, tuple)):
        behaviors = [behaviors]
    result = tuple(step) if isinstance(step, list) else step
    for behavior in reversed(behaviors):
        result = Wrap(handler=behavior, step=result)
    return result
```

**Usage:**
```python
use(timeout(30), let(df=fetch))
# → Wrap(_Timeout(30), Binding("df", fetch))

use([timeout(30), trace("fetch")], let(df=fetch))
# → Wrap(_Timeout(30), Wrap(_Trace("fetch"), Binding("df", fetch)))

use(timeout(120), [let(df=transform_data), let(_=write)])
# → Wrap(_Timeout(120), (Binding("df",...), SideEffect(...)))

use([timeout(120), trace("write")], [let(count=write_enriched)])
# → Wrap(_Timeout(120), Wrap(_Trace("write"), (Binding("count",...),)))
```

**Checklist:**
- [ ] single behavior → single `Wrap`
- [ ] list of behaviors → nested `Wrap`, innermost-first
- [ ] single node step → `Wrap(handler, step)`
- [ ] list of steps → `Wrap(handler, tuple(steps))`
- [ ] single behavior normalised to list

---

## `log`, `warn`, `error` — `primitives/core.py` *(GT-1 rows 19–21)*

```python
def log(template: str) -> Log:
    return Log(template=template, level="INFO")

def warn(template: str) -> Log:
    return Log(template=template, level="WARNING")

def error(template: str) -> Log:
    return Log(template=template, level="ERROR")
```

**Usage:**
```python
log("Starting {config.entity}")
warn("large batch — {df.count} rows")
error("failed: {entity}")
```

**Checklist:**
- [ ] `log` → `Log(level="INFO")`
- [ ] `warn` → `Log(level="WARNING")`
- [ ] `error` → `Log(level="ERROR")`
- [ ] template stored raw

---

## `measure` — `primitives/core.py` *(GT-1 row 22)*

```python
def measure(label: str, steps: list) -> Measure:
    return Measure(label=label, steps=tuple(steps))
```

**Usage:**
```python
measure("fetch", [let(pages=fetch_all), let(df=parse)])
measure("pipeline", [
    measure("fetch", [let(df=fetch)]),
    measure("enrich", [let(enriched=enrich)]),
])
```

**Checklist:**
- [ ] `steps` list → `tuple`
- [ ] nestable

---

## `result` — `primitives/core.py` *(GT-1 row 23)*

```python
def result(*args) -> Result | ResultRead:
    if len(args) == 1 and isinstance(args[0], str):
        return ResultRead(key=args[0])

    if len(args) == 1 and isinstance(args[0], Ref):
        return Result(writes=(ResultWrite(key=args[0].name, source=args[0]),))

    if len(args) == 1 and isinstance(args[0], StateRead):
        return Result(writes=(ResultWrite(key=args[0].key, source=args[0]),))

    if len(args) == 1 and isinstance(args[0], dict):
        return Result(writes=tuple(ResultWrite(k, v) for k, v in args[0].items()))

    if len(args) == 2 and isinstance(args[0], str):
        return Result(writes=(ResultWrite(key=args[0], source=args[1]),))

    if all(isinstance(a, tuple) and len(a) == 2 for a in args):
        return Result(writes=tuple(ResultWrite(k, v) for k, v in args))

    raise ValueError(f"result() called with unrecognised arguments: {args}")
```

**Usage:**
```python
result("x")                          # ResultRead("x")
result("key", ref("x"))              # Result(writes=(ResultWrite("key", Ref("x")),))
result("key", state("x"))            # Result(writes=(ResultWrite("key", StateRead("x")),))
result("key", "binding_name")        # Result(writes=(ResultWrite("key", "binding_name"),))
result("key", write_enriched)        # Result(writes=(ResultWrite("key", write_enriched),))
result(ref("enriched_df"))           # Result(writes=(ResultWrite("enriched_df", Ref("enriched_df")),))
result(state("entity_results"))      # Result(writes=(ResultWrite("entity_results", StateRead(...)),))
result({"df": "enriched_df", "count": "record_count"})
result(("df", "enriched_df"), ("count", "record_count"))
```

**Checklist:**
- [ ] `result("x")` — single string → `ResultRead`
- [ ] `result("key", ref("x"))` → `Result` with `ResultWrite`
- [ ] `result("key", state("x"))` → `Result` with `ResultWrite`
- [ ] `result("key", "binding")` → `Result` with string source
- [ ] `result("key", callable)` → `Result` with callable source
- [ ] `result(ref("x"))` → key inferred from `ref.name`
- [ ] `result(state("x"))` → key inferred from `StateRead.key`
- [ ] `result({"df": "enriched_df"})` → dict form
- [ ] `result(("df", "enriched_df"), ...)` → tuple pair form
- [ ] unrecognised args → `ValueError`

---

## `return_` — `primitives/core.py` *(GT-1 row 24)*

```python
def return_(*args) -> Return:
    if not args:
        return Return(outputs=None)
    return Return(outputs=args)
```

**Usage:**
```python
return_()
return_("df", "count")
return_({"out": "enriched_df"})
```

**Checklist:**
- [ ] `return_()` → `Return(outputs=None)`
- [ ] `return_("df", "count")` → `Return(outputs=("df", "count"))`
- [ ] `return_({"out": "binding"})` → `Return(outputs=({"out": "binding"},))`

---

# Part 3 — Supporting types

These are not nodes or primitives but must exist for the construction layer to be
complete. All live in `errors.py`, `fault.py`, and `behaviors.py`.

---

## Exception classes — `errors.py` *(GT-1 rows 32–37, GT-3)*

```python
class PipelineError(Exception):
    def __init__(self, message="", summary=None, cause=None):
        super().__init__(message)
        self.summary = summary   # RunSummary | None
        self.cause = cause       # Exception | None

class RetryableError(Exception): ...
class RateLimitError(RetryableError): ...
class NotFoundError(Exception): ...
class NonRecoverableError(Exception): ...

class ParallelStateConflict(Exception):
    """Raised when two parallel branches write to the same scalar state key."""
```

**Checklist:**
- [ ] `PipelineError` — carries `.summary` and `.cause`
- [ ] `RetryableError`
- [ ] `RateLimitError(RetryableError)` — subtype of `RetryableError`
- [ ] `NotFoundError`
- [ ] `NonRecoverableError`
- [ ] `ParallelStateConflict` — raised by runner when parallel branches conflict on a scalar state key

---

## Fault types — `fault.py` *(GT-1 rows 43–44, GT-2)*

```python
class Halt:
    """Any branch failure halts all parallel branches."""

class Continue:
    """All branches run; errors collected and re-raised at join."""
```

**Checklist:**
- [ ] `Halt` — plain class, no base, no fields
- [ ] `Continue` — plain class, no base, no fields

---

## `WrapHandler` and behavior factories — `behaviors.py` *(GT-1 rows 38–42, GT-4)*

```python
from typing import Protocol, Any, runtime_checkable

@runtime_checkable
class WrapHandler(Protocol):
    def before(self, ctx: Any) -> None: ...
    def after(self, ctx: Any) -> None: ...
    def on_error(self, ctx: Any, error: Exception) -> None: ...

class _StubHandler:
    def before(self, ctx): pass
    def after(self, ctx): pass
    def on_error(self, ctx, error): pass

class _Timeout(_StubHandler):
    def __init__(self, seconds: float): self.seconds = seconds

class _Trace(_StubHandler):
    def __init__(self, name: str): self.name = name

class _Throttle(_StubHandler):
    def __init__(self, rate: float): self.rate = rate

class _CircuitBreaker(_StubHandler):
    def __init__(self, threshold: int): self.threshold = threshold

def timeout(seconds: float) -> WrapHandler: return _Timeout(seconds)
def trace(name: str) -> WrapHandler: return _Trace(name)
def throttle(rate: float) -> WrapHandler: return _Throttle(rate)
def circuit_breaker(threshold: int) -> WrapHandler: return _CircuitBreaker(threshold)
```

**Checklist:**
- [ ] `WrapHandler` — `@runtime_checkable` Protocol
- [ ] `WrapHandler.before(ctx)` method
- [ ] `WrapHandler.after(ctx)` method
- [ ] `WrapHandler.on_error(ctx, error)` method
- [ ] `timeout(seconds)` factory — returns `WrapHandler`
- [ ] `trace(name)` factory — returns `WrapHandler`
- [ ] `throttle(rate)` factory — returns `WrapHandler`
- [ ] `circuit_breaker(threshold)` factory — returns `WrapHandler`
- [ ] all stubs satisfy `isinstance(stub, WrapHandler)`
