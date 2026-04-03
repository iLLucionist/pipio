# pipio — File Structure & Export Map
*What lives in which file. What each file imports. What each `__init__.py` exports.*
*GT row numbers reference `00_ground_tables.md`.*

---

## Directory structure

```
pipio/
    __init__.py
    fault.py
    errors.py
    behaviors.py
    run.py
    nodes/
        __init__.py
        core.py
        ref.py
    primitives/
        __init__.py
        core.py
        ref.py
tests/
    test_foundation.py
    test_nodes_ref.py
    test_nodes_core_bindings.py
    test_nodes_core_iteration.py
    test_nodes_core_conditionals.py
    test_nodes_core_transform.py
    test_nodes_core_control_flow.py
    test_nodes_core_parallel.py
    test_nodes_core_fault_tolerance.py
    test_nodes_core_observability.py
    test_nodes_core_terminal.py
    test_nodes_init.py
    test_primitives_ref.py
    test_primitives_bindings.py
    test_primitives_iteration.py
    test_primitives_conditionals.py
    test_primitives_transform.py
    test_primitives_control_flow.py
    test_primitives_parallel.py
    test_primitives_fault_tolerance.py
    test_primitives_observability.py
    test_primitives_terminal.py
    test_run_state.py
    test_run_api.py
    test_public_imports.py
```

## Test structure

- Tests live in the repository `tests/` directory, not under `src/pipio/`
- Prefer one test module per implementation phase or public surface area
- Constructor-layer tests assert shape and normalization, not execution
- Reference examples should be copied into tests with the smallest changes needed to make them assertable
- Runtime semantics such as injection, loop execution, scope unwinding, fault routing, and parallel joins belong to later runner tests, not this construction suite

---

## `pipio/fault.py`
*GT-2 — GT-1 rows: 43 `Halt`, 44 `Continue`*

**Contains:**
- `Halt` — plain class, no base, no fields
- `Continue` — plain class, no base, no fields

**Exports:** `Halt`, `Continue`

**Imported by:**
- `nodes/core.py` — type hint on `Parallel.on_error`
- `primitives/core.py` — default value for `parallel(on_error=Halt)`

**User import:** `from pipio.fault import Halt, Continue`

---

## `pipio/errors.py`
*GT-3 — GT-1 rows: 32 `PipelineError`, 33 `RetryableError`, 34 `RateLimitError`, 35 `NotFoundError`, 36 `NonRecoverableError`, 37 `ParallelStateConflict`*

**Contains:**
- `PipelineError(Exception)` — `.summary: RunSummary | None`, `.cause: Exception | None`
- `RetryableError(Exception)`
- `RateLimitError(RetryableError)`
- `NotFoundError(Exception)`
- `NonRecoverableError(Exception)`
- `ParallelStateConflict(Exception)` — raised when two parallel branches write the same scalar state key

**Exports:** all six

**`__all__`:** `["PipelineError", "RetryableError", "RateLimitError", "NotFoundError", "NonRecoverableError", "ParallelStateConflict"]`

**Imported by:**
- `pipio/__init__.py` — re-exported to users

**User import:** `from pipio.errors import PipelineError, ...`
Also re-exported from `pipio` directly: `from pipio import PipelineError, ...`

---

## `pipio/behaviors.py`
*GT-4 — GT-1 rows: 38 `WrapHandler`, 39 `timeout`, 40 `trace`, 41 `throttle`, 42 `circuit_breaker`*

**Contains:**
- `WrapHandler` — `@runtime_checkable Protocol` with `before(ctx)`, `after(ctx)`, `on_error(ctx, error)`
- `_StubHandler` — private base, implements protocol as no-ops
- `_Timeout(_StubHandler)` — carries `.seconds: float`
- `_Trace(_StubHandler)` — carries `.name: str`
- `_Throttle(_StubHandler)` — carries `.rate: float`
- `_CircuitBreaker(_StubHandler)` — carries `.threshold: int`
- `timeout(seconds: float) -> WrapHandler`
- `trace(name: str) -> WrapHandler`
- `throttle(rate: float) -> WrapHandler`
- `circuit_breaker(threshold: int) -> WrapHandler`

**Exports:** `WrapHandler`, `timeout`, `trace`, `throttle`, `circuit_breaker`

**`__all__`:** `["WrapHandler", "timeout", "trace", "throttle", "circuit_breaker"]`

**Imported by:**
- `nodes/core.py` — `WrapHandler` type hint on `Wrap.handler`

**Not re-exported from `pipio/__init__.py`** — users import directly:
`from pipio.behaviors import timeout, trace, throttle, circuit_breaker`

---

## `pipio/nodes/ref.py`
*GT-5 — GT-1 rows: 45 `Ref`, 46 `RefSet`, 47 `Predicate`, 48 `BinaryPredicate`, 49 `StateRead`*

**Contains:**
- `Ref` — frozen dataclass + dunder methods (chaining, comparisons, combinators, `.set()`)
- `RefSet` — frozen dataclass
- `Predicate` — frozen dataclass + `__and__`, `__or__`, `__hash__`
- `BinaryPredicate` — frozen dataclass + `__and__`, `__or__`
- `StateRead` — frozen dataclass + same dunders as `Ref` except `.set()`

**Exports:** `Ref`, `RefSet`, `Predicate`, `BinaryPredicate`, `StateRead`

**Import rules:**
- Imports nothing from `nodes/core.py` at module level
- `Ref.set()` imports `Mutate` from `nodes/core.py` **inside the method body only**
- `CurrentItem.__getattr__` imports `Ref` from this file inside the method body
  (defined in `nodes/core.py` — see that file)

---

## `pipio/nodes/core.py`
*GT-6 — GT-1 rows: 50–74 (all non-ref nodes)*

**Contains** (in declaration order):

*Imports at top:*
```python
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from pipio.nodes.ref import Ref, RefSet, Predicate, BinaryPredicate, StateRead
from pipio.fault import Halt, Continue
```

*Binding group:* `Binding`, `BindingBlock`, `SideEffect`, `Mutate`

*Iteration group:* `Each`, `CurrentItem`, `CurrentIndex`
- `CurrentItem.__getattr__` imports `Ref` inside method body, returns `Ref("__item__", (key,))`

*Conditional group:* `WhenClause`, `When`, `SkipIf`, `Throw`

*Transform group:* `BoundFn`, `Transform`

*Control flow group:* `Loop`, `Until`, `Repeat`

*Composition group:* `Parallel`

*Fault tolerance group:* `Attempt`, `Wrap`

*Observability group:* `Log`, `Measure`

*Terminal group:* `ResultWrite`, `ResultRead`, `Result`, `Return`

**Exports:** all classes listed above

**Import rules:**
- Imports from `nodes/ref.py` and `fault.py` only
- Imports nothing from `primitives/`
- Imports nothing from `run.py`

---

## `pipio/nodes/__init__.py`
*GT-7 — GT-1 row: 75 `Node` union + re-exports of all node types*

**Contains:**
- Re-exports from `nodes/core.py` — all node classes
- Re-exports from `nodes/ref.py` — all ref classes
- `Node` type alias — union of every concrete class, defined after all imports

**`__all__`:**
```python
__all__ = [
    "Node",
    "Binding", "BindingBlock", "SideEffect", "Mutate",
    "Each", "CurrentItem", "CurrentIndex",
    "WhenClause", "When", "SkipIf", "Throw",
    "BoundFn", "Transform",
    "Loop", "Until", "Repeat",
    "Parallel", "Attempt", "Wrap",
    "Log", "Measure",
    "ResultWrite", "ResultRead", "Result", "Return",
    "Ref", "RefSet", "Predicate", "BinaryPredicate", "StateRead",
]
```

**Not imported by users directly** — `pipio.nodes` is the internal layer.

---

## `pipio/primitives/ref.py`
*GT-8 — GT-1 rows: 2 `ref`, 4 `state`*

**Contains:**
- `ref(name: str) -> Ref`
- `state(key: str) -> StateRead`

**Exports:** `ref`, `state`

**Import rules:**
- `from pipio.nodes.ref import Ref, StateRead`
- Imports nothing from `primitives/core.py`

---

## `pipio/primitives/core.py`
*GT-9 — GT-1 rows: 1, 3, 5–24 (all primitives except ref and state)*

**Contains** (in declaration order):
`let`, `mutate`, `each`, `item`, `i`, `when`, `skip_if`, `throw`,
`transform`, `call`, `loop`, `until`, `repeat`, `parallel`,
`attempt`, `use`, `log`, `warn`, `error`, `measure`, `result`, `return_`

**Imports at top:**
```python
from pipio.nodes.core import (
    Binding, BindingBlock, SideEffect, Mutate,
    Each, CurrentItem, CurrentIndex,
    WhenClause, When, SkipIf, Throw,
    BoundFn, Transform,
    Loop, Until, Repeat,
    Parallel, Attempt, Wrap,
    Log, Measure,
    ResultWrite, ResultRead, Result, Return,
)
from pipio.nodes.ref import Ref, StateRead
from pipio.fault import Halt
```

**Export rules:**
- All 22 functions are public
- Imports nothing from `primitives/ref.py` — `ref` and `state` are separate

---

## `pipio/primitives/__init__.py`
*GT-12 — re-exports all 24 primitives*

**Re-exports from `primitives/ref.py`:** `ref`, `state`

**Re-exports from `primitives/core.py`:** all 22 primitives

**`__all__`:**
```python
__all__ = [
    "ref", "state",
    "let", "mutate",
    "each", "item", "i",
    "when", "skip_if", "throw",
    "transform", "call",
    "loop", "until", "repeat",
    "parallel",
    "attempt", "use",
    "log", "warn", "error", "measure",
    "result", "return_",
]
```

---

## `pipio/run.py`
*GT-10 — GT-1 rows: 25–31 (Context, run, validate, describe, RunSummary, State, FrozenState)*

**Contains:**
- `FrozenState` — plain class, read-only dict wrapper
- `State` — plain class, mutable accumulator
- `RunSummary` — frozen dataclass stub
- `Context` — frozen dataclass
- `run(pipeline, ctx)` — stub, raises `NotImplementedError`
- `validate(pipeline, ctx)` — stub, raises `NotImplementedError`
- `describe(pipeline)` — stub, raises `NotImplementedError`

**Exports:** `FrozenState`, `State`, `RunSummary`, `Context`, `run`, `validate`, `describe`

**`__all__`:**
```python
__all__ = [
    "FrozenState", "State", "RunSummary",
    "Context", "run", "validate", "describe",
]
```

**Import rules:**
- `from pipio.nodes import Node` — for stub type hints only
- Imports nothing from `primitives/`

**User import:** `from pipio.run import Context, run, validate, describe, RunSummary`

---

## `pipio/__init__.py`
*GT-11 — GT-1 rows: 1–24 (all primitives), 32–37 (all errors)*

**Re-exports from `pipio.primitives`:**
all 24 primitive functions (`ref`, `state`, `let`, `mutate`, `each`, `item`, `i`,
`when`, `skip_if`, `throw`, `transform`, `call`, `loop`, `until`, `repeat`,
`parallel`, `attempt`, `use`, `log`, `warn`, `error`, `measure`, `result`, `return_`)

**Re-exports from `pipio.errors`:**
`PipelineError`, `RetryableError`, `RateLimitError`, `NotFoundError`,
`NonRecoverableError`, `ParallelStateConflict`

**Does NOT re-export:**
- `pipio.behaviors` — user imports directly: `from pipio.behaviors import timeout, trace`
- `pipio.fault` — user imports directly: `from pipio.fault import Halt, Continue`
- `pipio.run` — user imports directly: `from pipio.run import Context, run`
- `pipio.nodes` — internal; users do not import node classes

**`__all__`:**
```python
__all__ = [
    # primitives
    "ref", "state",
    "let", "mutate",
    "each", "item", "i",
    "when", "skip_if", "throw",
    "transform", "call",
    "loop", "until", "repeat",
    "parallel",
    "attempt", "use",
    "log", "warn", "error", "measure",
    "result", "return_",
    # errors
    "PipelineError", "RetryableError", "RateLimitError",
    "NotFoundError", "NonRecoverableError", "ParallelStateConflict",
]
```

---

## Import dependency graph

```
fault.py            (no pipio imports)
errors.py           (no pipio imports)
behaviors.py        (no pipio imports)

nodes/ref.py        (no module-level pipio imports)
                    Ref.set() → Mutate from nodes/core.py  [method-body only]
                    CurrentItem.__getattr__ → Ref from nodes/ref.py  [method-body only, defined in core.py]

nodes/core.py       ← nodes/ref.py
                    ← fault.py

nodes/__init__.py   ← nodes/core.py
                    ← nodes/ref.py

primitives/ref.py   ← nodes/ref.py

primitives/core.py  ← nodes/core.py
                    ← nodes/ref.py
                    ← fault.py

primitives/__init__.py  ← primitives/core.py
                        ← primitives/ref.py

run.py              ← nodes/__init__.py  (Node, for type hints)

pipio/__init__.py   ← primitives/__init__.py
                    ← errors.py
```

**No cycles.** The only cross-package method-body imports are:
1. `Ref.set()` → `Mutate` (defined after `Ref` in the import chain)
2. `CurrentItem.__getattr__` → `Ref` (same file as `Ref`, safe)
