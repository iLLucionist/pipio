# pipio — Ground Tables
*Derived from exhaustive 8-chunk read of `pipio_primitives_reference_v3_3.md`.*
*3-pass extraction: symbols → primitive requirements → node requirements.*
*Updated as each implementation file is written.*

---

## How to use this document

**Master symbol table (GT-1):** every public symbol from v3.3. Static. Never changes.

**Per-file coverage tables (GT-2 through GT-9):** one table per file. Each row
maps a symbol from GT-1 to its implementation status. Updated to `done` as each
file is written.

**Decision log (GT-10):** design decisions made during implementation. Append-only.

---

## GT-1 — Master symbol table

Every named symbol from v3.3. Derived from imports block (lines 1547–1567),
quick reference (lines 1510–1541), and full section read.

### GT-1A — Primitives (`from pipio import ...`)

| # | Symbol | Signature | Node(s) produced | Primitive file | Node file | In scope |
|---|---|---|---|---|---|---|
| 1 | `let` | `let(**kwargs)` | `Binding` \| `BindingBlock` \| `SideEffect` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 2 | `ref` | `ref(name: str)` | `Ref` | `primitives/ref.py` | `nodes/ref.py` | ✓ |
| 3 | `mutate` | `mutate(target, fn)` | `Mutate` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 4 | `state` (expr) | `state(key: str)` | `StateRead` | `primitives/ref.py` | `nodes/ref.py` | ✓ |
| 5 | `each` | `each(source, steps)` | `Each` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 6 | `item` | `item()` | `CurrentItem` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 7 | `i` | `i()` | `CurrentIndex` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 8 | `when` | `when(*args, otherwise=None)` | `When`, `WhenClause` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 9 | `skip_if` | `skip_if(condition, step)` | `SkipIf` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 10 | `throw` | `throw(error)` | `Throw` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 11 | `transform` | `transform(source, *steps)` | `Transform` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 12 | `call` | `call(fn, **kwargs)` | `BoundFn` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 13 | `loop` | `loop(condition, steps)` | `Loop` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 14 | `until` | `until(condition, steps)` | `Until` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 15 | `repeat` | `repeat(count, steps)` | `Repeat` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 16 | `parallel` | `parallel(*branches, on_error=Halt)` | `Parallel` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 17 | `attempt` | `attempt(step, otherwise=None)` | `Attempt` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 18 | `use` | `use(behaviors, step)` | `Wrap` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 19 | `log` | `log(template: str)` | `Log` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 20 | `warn` | `warn(template: str)` | `Log` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 21 | `error` | `error(template: str)` | `Log` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 22 | `measure` | `measure(label, steps)` | `Measure` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 23 | `result` | `result(*args)` | `Result` \| `ResultWrite` \| `ResultRead` | `primitives/core.py` | `nodes/core.py` | ✓ |
| 24 | `return_` | `return_(*args)` | `Return` | `primitives/core.py` | `nodes/core.py` | ✓ |

### GT-1B — `pipio.run` symbols

| # | Symbol | Kind | File | In scope | Notes |
|---|---|---|---|---|---|
| 25 | `Context` | frozen dataclass | `run.py` | ✓ | All framework fields + strategies + state |
| 26 | `run` | function | `run.py` | stub only | Returns `(RunSummary, results)` |
| 27 | `validate` | function | `run.py` | stub only | Runner concern |
| 28 | `describe` | function | `run.py` | stub only | Runner concern |
| 29 | `RunSummary` | frozen dataclass | `run.py` | ✓ stub | status, succeeded, duration, steps, errors, manifest, state |
| 30 | `State` | plain class | `run.py` | ✓ | Injected by name; attr+method style; append; increment; snapshot |
| 31 | `FrozenState` | plain class | `run.py` | ✓ | Read-only; returned by State.snapshot() |

### GT-1C — `pipio.errors` symbols

| # | Symbol | Kind | File | In scope | Notes |
|---|---|---|---|---|---|
| 32 | `PipelineError` | exception | `errors.py` | ✓ | `.summary`, `.cause` |
| 33 | `RetryableError` | exception | `errors.py` | ✓ | |
| 34 | `RateLimitError` | exception | `errors.py` | ✓ | Subclass of RetryableError |
| 35 | `NotFoundError` | exception | `errors.py` | ✓ | |
| 36 | `NonRecoverableError` | exception | `errors.py` | ✓ | |
| 37 | `ParallelStateConflict` | exception | `errors.py` | ✓ | Mentioned line 567; not in imports block — gap in v3.3 imports |

### GT-1D — `pipio.behaviors` symbols

| # | Symbol | Kind | File | In scope | Notes |
|---|---|---|---|---|---|
| 38 | `WrapHandler` | Protocol | `behaviors.py` | ✓ | before(ctx), after(ctx), on_error(ctx, error); runtime_checkable |
| 39 | `timeout` | factory fn | `behaviors.py` | ✓ stub | timeout(seconds) → WrapHandler |
| 40 | `trace` | factory fn | `behaviors.py` | ✓ stub | trace(name) → WrapHandler |
| 41 | `throttle` | factory fn | `behaviors.py` | ✓ stub | throttle(rate) → WrapHandler |
| 42 | `circuit_breaker` | factory fn | `behaviors.py` | ✓ stub | circuit_breaker(threshold) → WrapHandler |

### GT-1E — `pipio.fault` symbols

| # | Symbol | Kind | File | In scope | Notes |
|---|---|---|---|---|---|
| 43 | `Halt` | plain class | `fault.py` | ✓ | Any failure halts all branches |
| 44 | `Continue` | plain class | `fault.py` | ✓ | All branches run; errors collected at join |

### GT-1F — Internal node classes

| # | Node | File | Fields | Special methods | Produced by |
|---|---|---|---|---|---|
| 45 | `Ref` | `nodes/ref.py` | `name:str`, `path:tuple[str\|int,...]` | `__getattr__`(guard `_`), `__getitem__`, `__eq__`/`__ne__`/`__lt__`/`__le__`/`__gt__`/`__ge__`→Predicate, `__and__`/`__or__`→BinaryPredicate, `__hash__`, `set(fn)`→Mutate | `ref(name)` |
| 46 | `RefSet` | `nodes/ref.py` | `target:Ref`, `fn:Any` | none | `ref("x")[key].set(fn)` |
| 47 | `Predicate` | `nodes/ref.py` | `ref:Any`, `op:str`, `value:Any` | `__and__`→BinaryPredicate, `__or__`→BinaryPredicate, `__hash__` | comparison ops on Ref/StateRead |
| 48 | `BinaryPredicate` | `nodes/ref.py` | `left:Any`, `op:str`, `right:Any` | `__and__`→BinaryPredicate, `__or__`→BinaryPredicate | `&` `\|` on Ref/Predicate/StateRead |
| 49 | `StateRead` | `nodes/ref.py` | `key:str`, `path:tuple[str\|int,...]` | same as Ref except no `.set()` | `state(key)` |
| 50 | `Binding` | `nodes/core.py` | `name:str`, `fn:Any` | none | `let(name=fn)` |
| 51 | `BindingBlock` | `nodes/core.py` | `bindings:tuple[Binding,...]` | none | `let(a=fn, b=fn2)` |
| 52 | `SideEffect` | `nodes/core.py` | `fn:Any` | none | `let(_=fn)` |
| 53 | `Mutate` | `nodes/core.py` | `target:Ref`, `fn:Any` | none | `mutate(ref("x").attr, fn)` or `ref("x").attr.set(fn)` |
| 54 | `Each` | `nodes/core.py` | `source:Any`, `steps:tuple` | none | `each(source, steps)` |
| 55 | `CurrentItem` | `nodes/core.py` | none | `__getattr__`→`Ref("__item__",(key,))` | `item()` |
| 56 | `CurrentIndex` | `nodes/core.py` | none | none | `i()` |
| 57 | `WhenClause` | `nodes/core.py` | `condition:Any`, `steps:tuple` | none | built by `when()` |
| 58 | `When` | `nodes/core.py` | `conditions:tuple[WhenClause,...]`, `otherwise:tuple\|None` | none | `when(*args)` |
| 59 | `SkipIf` | `nodes/core.py` | `condition:Any`, `step:Any` | none | `skip_if(condition, step)` |
| 60 | `Throw` | `nodes/core.py` | `error:Any` | none | `throw(error)` |
| 61 | `BoundFn` | `nodes/core.py` | `fn:Any`, `kwargs:tuple[tuple[str,Any],...]` | none | `call(fn, **kwargs)` |
| 62 | `Transform` | `nodes/core.py` | `source:Any`, `steps:tuple` | none | `transform(source, *steps)` |
| 63 | `Loop` | `nodes/core.py` | `condition:Any`, `steps:tuple` | none | `loop(condition, steps)` |
| 64 | `Until` | `nodes/core.py` | `condition:Any`, `steps:tuple` | none | `until(condition, steps)` |
| 65 | `Repeat` | `nodes/core.py` | `count:Any`, `steps:tuple` | none | `repeat(count, steps)` |
| 66 | `Parallel` | `nodes/core.py` | `branches:tuple[tuple,...]`, `on_error:type` | none | `parallel(*branches)` |
| 67 | `Attempt` | `nodes/core.py` | `step:Any`, `otherwise:Any` | none | `attempt(step, otherwise)` |
| 68 | `Wrap` | `nodes/core.py` | `handler:Any`, `step:Any` | none | `use(behaviors, step)` |
| 69 | `Log` | `nodes/core.py` | `template:str`, `level:str="INFO"` | none | `log()`, `warn()`, `error()` |
| 70 | `Measure` | `nodes/core.py` | `label:str`, `steps:tuple` | none | `measure(label, steps)` |
| 71 | `ResultWrite` | `nodes/core.py` | `key:str`, `source:Any` | none | write forms of `result()` |
| 72 | `ResultRead` | `nodes/core.py` | `key:str` | none | `result("x")` single string |
| 73 | `Result` | `nodes/core.py` | `writes:tuple[ResultWrite,...]` | none | write forms of `result()` |
| 74 | `Return` | `nodes/core.py` | `outputs:Any=None` | none | `return_(*args)` |
| 75 | `Node` | `nodes/__init__.py` | type alias = union of 45–74 | — | defined last |

### GT-1G — Out of scope (mentioned in v3.3, runner concern only)

| Symbol | Where mentioned | Why out of scope |
|---|---|---|
| `InjectionError` | line 111 | Raised by runner during inject_and_call |
| `ValidationError` | line 284 | Raised by validate() at plan time |
| `SequentialExecutor` | line 1077 | Execution strategy, not construction |
| `ThreadedExecutor` | line 1077 | Execution strategy, not construction |
| `SparkExecutor` | line 1078 | Execution strategy, not construction |

---

## GT-2 — `pipio/fault.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 43 | `Halt` | plain class, no base, no fields | ✓ done |
| 44 | `Continue` | plain class, no base, no fields | ✓ done |

---

## GT-3 — `pipio/errors.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 32 | `PipelineError` | Exception subclass; `__init__(message, summary=None, cause=None)`; `.summary` and `.cause` attrs | ✓ done |
| 33 | `RetryableError` | Exception subclass | ✓ done |
| 34 | `RateLimitError` | RetryableError subclass | ✓ done |
| 35 | `NotFoundError` | Exception subclass | ✓ done |
| 36 | `NonRecoverableError` | Exception subclass | ✓ done |
| 37 | `ParallelStateConflict` | Exception subclass; raised when parallel branches write same scalar state key | ✓ done |

---

## GT-4 — `pipio/behaviors.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 38 | `WrapHandler` | `@runtime_checkable Protocol`; methods: `before(ctx)`, `after(ctx)`, `on_error(ctx, error)` | ✓ done |
| 39 | `timeout` | factory fn; `timeout(seconds: float) -> WrapHandler`; stub impl | ✓ done |
| 40 | `trace` | factory fn; `trace(name: str) -> WrapHandler`; stub impl | ✓ done |
| 41 | `throttle` | factory fn; `throttle(rate: float) -> WrapHandler`; stub impl | ✓ done |
| 42 | `circuit_breaker` | factory fn; `circuit_breaker(threshold: int) -> WrapHandler`; stub impl | ✓ done |

---

## GT-5 — `pipio/nodes/ref.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 45 | `Ref` | `@dataclass(frozen=True)`; fields: `name:str`, `path:tuple[str\|int,...]=()`; `__getattr__`(guard `_`→AttributeError); `__getitem__`; `__eq__`/`__ne__`/`__lt__`/`__le__`/`__gt__`/`__ge__`→Predicate; `__and__`/`__or__`→BinaryPredicate; `__hash__=hash((name,path))`; `set(fn)`→Mutate via method-body import | ✓ done |
| 46 | `RefSet` | `@dataclass(frozen=True)`; fields: `target:Ref`, `fn:Any`; same semantics as Mutate | ✓ done |
| 47 | `Predicate` | `@dataclass(frozen=True)`; fields: `ref:Any`, `op:str`, `value:Any`; `__and__`→BinaryPredicate; `__or__`→BinaryPredicate; `__hash__=hash((ref,op))` | ✓ done |
| 48 | `BinaryPredicate` | `@dataclass(frozen=True)`; fields: `left:Any`, `op:str`, `right:Any`; `__and__`→BinaryPredicate; `__or__`→BinaryPredicate | ✓ done |
| 49 | `StateRead` | `@dataclass(frozen=True)`; fields: `key:str`, `path:tuple[str\|int,...]=()`; same methods as Ref EXCEPT no `.set()`; read-only in pipeline expressions | ✓ done |

---

## GT-6 — `pipio/nodes/core.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 50 | `Binding` | `@dataclass(frozen=True)`; `name:str`, `fn:Any` | ✓ done |
| 51 | `BindingBlock` | `@dataclass(frozen=True)`; `bindings:tuple[Binding,...]` | ✓ done |
| 52 | `SideEffect` | `@dataclass(frozen=True)`; `fn:Any` | ✓ done |
| 53 | `Mutate` | `@dataclass(frozen=True)`; `target:Ref`, `fn:Any`; same node as `ref("x").attr.set(fn)` | ✓ done |
| 54 | `Each` | `@dataclass(frozen=True)`; `source:Any`, `steps:tuple`; scope boundary | ✓ done |
| 55 | `CurrentItem` | `@dataclass(frozen=True)`; no fields; `__getattr__`→`Ref("__item__",(key,))` for `item().attr` support | ✓ done |
| 56 | `CurrentIndex` | `@dataclass(frozen=True)`; no fields; no `__getattr__` needed | ✓ done |
| 57 | `WhenClause` | `@dataclass(frozen=True)`; `condition:Any`, `steps:tuple`; condition may be exc class | ✓ done |
| 58 | `When` | `@dataclass(frozen=True)`; `conditions:tuple[WhenClause,...]`, `otherwise:tuple\|None`; not scope boundary | ✓ done |
| 59 | `SkipIf` | `@dataclass(frozen=True)`; `condition:Any`, `step:Any` (Node or tuple) | ✓ done |
| 60 | `Throw` | `@dataclass(frozen=True)`; `error:Any` (class or instance) | ✓ done |
| 61 | `BoundFn` | `@dataclass(frozen=True)`; `fn:Any`, `kwargs:tuple[tuple[str,Any],...]` sorted | ✓ done |
| 62 | `Transform` | `@dataclass(frozen=True)`; `source:Any`, `steps:tuple` (callable\|BoundFn\|Each\|When) | ✓ done |
| 63 | `Loop` | `@dataclass(frozen=True)`; `condition:Any`, `steps:tuple` | ✓ done |
| 64 | `Until` | `@dataclass(frozen=True)`; `condition:Any`, `steps:tuple` | ✓ done |
| 65 | `Repeat` | `@dataclass(frozen=True)`; `count:Any` (int\|str\|callable), `steps:tuple` | ✓ done |
| 66 | `Parallel` | `@dataclass(frozen=True)`; `branches:tuple[tuple,...]`, `on_error:type` | ✓ done |
| 67 | `Attempt` | `@dataclass(frozen=True)`; `step:Any`, `otherwise:Any` (Node\|When\|type\|Exception\|None) | ✓ done |
| 68 | `Wrap` | `@dataclass(frozen=True)`; `handler:Any`, `step:Any` (Node or tuple) | ✓ done |
| 69 | `Log` | `@dataclass(frozen=True)`; `template:str`, `level:str="INFO"` | ✓ done |
| 70 | `Measure` | `@dataclass(frozen=True)`; `label:str`, `steps:tuple`; nestable | ✓ done |
| 71 | `ResultWrite` | `@dataclass(frozen=True)`; `key:str`, `source:Any` | ✓ done |
| 72 | `ResultRead` | `@dataclass(frozen=True)`; `key:str` | ✓ done |
| 73 | `Result` | `@dataclass(frozen=True)`; `writes:tuple[ResultWrite,...]` | ✓ done |
| 74 | `Return` | `@dataclass(frozen=True)`; `outputs:Any=None` | ✓ done |

---

## GT-7 — `pipio/nodes/__init__.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 75 | `Node` | type alias = `Ref \| RefSet \| Predicate \| BinaryPredicate \| StateRead \| Binding \| BindingBlock \| SideEffect \| Mutate \| Each \| CurrentItem \| CurrentIndex \| WhenClause \| When \| SkipIf \| Throw \| BoundFn \| Transform \| Loop \| Until \| Repeat \| Parallel \| Attempt \| Wrap \| Log \| Measure \| ResultWrite \| ResultRead \| Result \| Return`; defined after all imports | ✓ done |
| — | re-exports | All 30 node types re-exported; `__all__` defined | ✓ done |

---

## GT-8 — `pipio/primitives/ref.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 2 | `ref` | `ref(name: str) -> Ref`; returns `Ref(name=name, path=())` | ✓ done |
| 4 | `state` | `state(key: str) -> StateRead`; returns `StateRead(key=key, path=())`; read-only in pipeline expressions | ✓ done |

---

## GT-9 — `pipio/primitives/core.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 1 | `let` | single kwarg→Binding; multi→BindingBlock (insertion order); `_`→SideEffect; zero→ValueError | ✓ done |
| 3 | `mutate` | `mutate(target: Ref, fn) -> Mutate`; same node as `ref("x").attr.set(fn)` | ✓ done |
| 5 | `each` | `each(source, steps: list) -> Each`; steps→tuple; source: str\|Ref\|StateRead | ✓ done |
| 6 | `item` | `item() -> CurrentItem` | ✓ done |
| 7 | `i` | `i() -> CurrentIndex` | ✓ done |
| 8 | `when` | 3 call shapes; shape1=single cond; shape2=tuple pairs; shape3=single callable (transform); exception classes valid in shape2 (attempt); otherwise list→tuple | ✓ done |
| 9 | `skip_if` | `skip_if(cond, step)`; step may be list→tuple | ✓ done |
| 10 | `throw` | `throw(error)`; error = class or instance | ✓ done |
| 11 | `transform` | `transform(source, *steps) -> Transform`; source=str or callable; steps→tuple | ✓ done |
| 12 | `call` | `call(fn, **kwargs) -> BoundFn`; kwargs sorted tuple of pairs | ✓ done |
| 13 | `loop` | `loop(cond, steps) -> Loop`; steps→tuple | ✓ done |
| 14 | `until` | `until(cond, steps) -> Until`; steps→tuple | ✓ done |
| 15 | `repeat` | `repeat(count, steps) -> Repeat`; count=int\|str\|callable; steps→tuple | ✓ done |
| 16 | `parallel` | `parallel(*branches, on_error=Halt) -> Parallel`; each branch list→tuple; branches→tuple[tuple,...] | ✓ done |
| 17 | `attempt` | `attempt(step, otherwise=None) -> Attempt`; otherwise stored as-is | ✓ done |
| 18 | `use` | `use(behaviors, step) -> Wrap`; single→list; nests innermost-first via reversed(); step list→tuple | ✓ done |
| 19 | `log` | `log(template) -> Log(template, "INFO")` | ✓ done |
| 20 | `warn` | `warn(template) -> Log(template, "WARNING")` | ✓ done |
| 21 | `error` | `error(template) -> Log(template, "ERROR")` | ✓ done |
| 22 | `measure` | `measure(label, steps) -> Measure`; steps→tuple | ✓ done |
| 23 | `result` | 8 write forms + 1 read form; single str→ResultRead; unrecognised→ValueError | ✓ done |
| 24 | `return_` | `return_(*args) -> Return`; no args→outputs=None; args→outputs=args | ✓ done |

---

## GT-10 — `pipio/run.py` coverage

| GT-1 # | Symbol | Required | Status |
|---|---|---|---|
| 30 | `State` | plain class; `__getattr__`(guard `_`); `__setattr__`(guard `_`); `get`; `set`; `update`(atomic); `append`(parallel-safe); `increment`(parallel-safe); `snapshot()→FrozenState` | ✓ done |
| 31 | `FrozenState` | plain class; `__init__(data:dict)` stores copy; `__getattr__`→reads dict; `__setattr__`→raises AttributeError; `__getitem__` | ✓ done |
| 29 | `RunSummary` | `@dataclass(frozen=True)` stub; fields: `status:str=""`, `succeeded:bool=False`, `duration:float=0.0`, `steps:tuple=()`, `errors:tuple=()`, `manifest:dict`, `state:Any=None` | ✓ done |
| 25 | `Context` | `@dataclass(frozen=True)`; fields: `entity`, `entity_set`, `run_id`(uuid4), `utc`(datetime.now(UTC)), `base_path`, `config_path`, `initial_load:bool=False`, `toggles:dict`, `stages:dict`, `strategies:dict`, `state:State`; field values may be callables (stored as-is) | ✓ done |
| 26 | `run` | stub; `run(pipeline, ctx) -> NotImplementedError` | ✓ done |
| 27 | `validate` | stub; `validate(pipeline, ctx) -> NotImplementedError` | ✓ done |
| 28 | `describe` | stub; `describe(pipeline) -> NotImplementedError` | ✓ done |

---

## GT-11 — `pipio/__init__.py` coverage

| Symbol group | Required | Status |
|---|---|---|
| All 24 primitives (GT-1A) | re-exported from `pipio.primitives` | ✓ done |
| `PipelineError`, `RetryableError`, `RateLimitError`, `NotFoundError`, `NonRecoverableError`, `ParallelStateConflict` | re-exported from `pipio.errors` | ✓ done |
| `pipio.behaviors` | NOT re-exported — user imports directly | ✓ done |
| `pipio.fault` | NOT re-exported — user imports directly | ✓ done |
| `pipio.run` | NOT re-exported — user imports directly | ✓ done |
| `pipio.nodes` | NOT re-exported — internal | ✓ done |
| `__all__` | defined explicitly | ✓ done |

---

## GT-12 — `pipio/primitives/__init__.py` coverage

| Symbol group | Required | Status |
|---|---|---|
| `ref`, `state` | re-exported from `primitives/ref.py` | ✓ done |
| All 22 other primitives | re-exported from `primitives/core.py` | ✓ done |
| `__all__` | defined explicitly | ✓ done |

---

## GT-13 — Decision log

| # | Decision | Rationale | Ref |
|---|---|---|---|
| D1 | `state()` primitive is read-only in pipeline expressions | v3.3 line 555 explicit: "state() reads; step functions write. There is no state('key', value) write form." `StateRead` node has no `.set()` | v3.3 line 555–557 |
| D2 | `ParallelStateConflict` belongs in `errors.py` despite not appearing in v3.3 imports block | Mentioned at line 567, must exist for construction layer to be complete | v3.3 line 567 |
| D3 | `CurrentItem.__getattr__` returns `Ref("__item__", (key,))` | v3.3 line 669 shows `item().source`, `item().target` used as kwargs in `call()`. Construction layer must produce a valid node from `item().attr` access | v3.3 line 667–670 |
| D4 | No base `Node` class — `Node` is a type union alias | Keeps dataclasses independent; no inheritance ceremony; `match` dispatch in runner does not need base class | Design decision |
| D5 | `__all__` required in every `__init__.py` and every module | Explicit exports prevent accidental leakage of internal names | Convention |
| D6 | `Ref.set()` and `Mutate` produced by `mutate()` are the same node class | v3.3 line 447: "mutate(ref("x").attr, fn) and ref("x").attr.set(fn) produce the same AST node" | v3.3 line 447 |
| D7 | `RefSet` exists as a distinct type for index-path writes only | Produced by `ref("x")[key].set(fn)` — index access path. Runner treats identically to Mutate. Named distinctly for clarity. | Design decision |
| D8 | `StateRead.__getattr__` rejects `"set"` in addition to private names | `state()` is read-only in pipeline expressions. Allowing `.set` to chain would silently create a bogus state path instead of enforcing the no-write rule. | v3.3 line 555–557 |
| D9 | `Ref.__getitem__` uses private `str`/`int` marker subclasses internally to preserve the public `Ref(name, path)` shape while still distinguishing index-path `.set()` from attribute-path `.set()` | Needed to satisfy both constraints: `Ref` publicly exposes only `name` and `path`, and `ref("x")[key].set(fn)` must produce `RefSet` | Design decision |
