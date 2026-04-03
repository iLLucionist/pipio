# pipio — Implementation Phases
*Construction layer only. No runner, no execution, no I/O.*

If every phase in this document is complete, the pipio primitives reference v3.3 is
fully implemented as working code.

---

## Scope

**In scope:**
- All AST node dataclasses
- All primitive constructor functions
- `Context`, `State`, `FrozenState` data structures
- `RunSummary` stub (referenced by `PipelineError.summary` and `run()` return type)
- All exception classes including `ParallelStateConflict`
- `WrapHandler` protocol and behavior factory stubs
- `Halt`, `Continue` fault types
- `Node` union type alias
- `run()`, `validate()`, `describe()` stubs (raise `NotImplementedError`)

**Out of scope:**
- `run()` implementation
- `validate()` implementation
- `describe()` implementation
- Runner dispatch loop
- Injection logic
- Strategy activation
- Error routing
- Any I/O

---

## Ground table reference

The master symbol table, per-file coverage tables, and decision log live in
`00_ground_tables.md`. Every phase below references GT-1 row numbers from that
document. All 75 rows in GT-1 must be marked `✓ done` before implementation is
complete.

**Phase → GT coverage map:**

| Phase | GT-1 rows covered | Implemented | Unit Test | Checked My Work |
|---|---|---|---|---|
| N1 | 32–44 (errors, behaviors, fault) | done | done | done |
| N2 | 45–49 (ref nodes) | done | done | done |
| N3 | 50–53 (binding nodes) | done | done | done |
| N4 | 54–56 (iteration nodes) | done | done | done |
| N5 | 57–60 (conditional nodes) | done | done | done |
| N6 | 61–62 (transform nodes) | done | done | done |
| N7 | 63–65 (control flow nodes) | done | done | done |
| N8 | 66 (composition nodes) | done | done | done |
| N9 | 67–68 (fault tolerance nodes) | done | done | done |
| N10 | 69–70 (observability nodes) | done | done | done |
| N11 | 71–74 (terminal nodes) | done | done | done |
| N12 | 30–31 (State, FrozenState) | done | done | done |
| N13 | 75 (Node union) | done | done | done |
| P1 | 2, 4 (ref, state primitives) | done | done | done |
| P2 | 1, 3 (let, mutate) | done | done | done |
| P3 | 5–7 (each, item, i) | done | done | done |
| P4 | 8–10 (when, skip_if, throw) | done | done | done |
| P5 | 11–12 (transform, call) | done | done | done |
| P6 | 13–15 (loop, until, repeat) | done | done | done |
| P7 | 16 (parallel) | done | done | done |
| P8 | 17–18 (attempt, use) | done | done | done |
| P9 | 19–22 (log, warn, error, measure) | done | done | done |
| P10 | 23–24 (result, return_) | done | done | done |
| P11 | 25–29 (Context, run stubs, RunSummary) | done | done | done |
| P12 | GT-11, GT-12 (__init__ wiring) | done | done | done |

---

## Convention — applies to every phase

- Every node dataclass is `@dataclass(frozen=True)`. No exceptions.
- Every field holding a collection of nodes is `tuple[..., ...]`, never `list`.
- Primitive constructor functions accept `list` from callers and convert to `tuple` internally.
- No node class inherits from a base class. `Node` is a union type alias, not a base.
- No primitive executes anything. Every primitive returns a node.

## Test Contract — applies to every phase

- Every phase is complete only when its code **and** its unit tests exist.
- Tests are written from the v3.3 primitive reference first, then checked against the implementation docs.
- Construction-layer tests assert AST shape, dataclass fields, tuple normalization, import/export wiring, and documented constructor behaviour.
- Runner concerns are explicitly deferred. If a doc sentence describes runtime execution, scope handling, injection, or fault routing, the test should note "runner concern" and stop at construction shape.
- Every documented constructor variant in the reference should either have a direct unit test or be listed as deferred because its primitive is not yet implemented.
- Where the reference includes examples, prefer translating those examples into assertions instead of inventing new shapes.

## Phase Test Map

Use this map to decide what test file to add and what that file must prove before a phase is marked done.

| Phase | Primary test file | Minimum proof |
|---|---|---|
| N1 | `tests/test_foundation.py` | Exceptions, fault markers, `WrapHandler` protocol, stub behavior factories, public exports |
| N2 | `tests/test_nodes_ref.py` | `Ref`, `RefSet`, `Predicate`, `BinaryPredicate`, `StateRead` path building, comparisons, combinators, hashes |
| N3 | `tests/test_nodes_core_bindings.py` | `Binding`, `BindingBlock`, `SideEffect`, `Mutate` dataclass shapes |
| N4 | `tests/test_nodes_core_iteration.py` | `Each`, `CurrentItem`, `CurrentIndex` construction and `item().attr` sentinel shape |
| N5 | `tests/test_nodes_core_conditionals.py` | `WhenClause`, `When`, `SkipIf`, `Throw` shapes |
| N6 | `tests/test_nodes_core_transform.py` | `BoundFn`, `Transform` storage and ordering |
| N7 | `tests/test_nodes_core_control_flow.py` | `Loop`, `Until`, `Repeat` shapes |
| N8 | `tests/test_nodes_core_parallel.py` | `Parallel` branch tuple normalization and `on_error` storage |
| N9 | `tests/test_nodes_core_fault_tolerance.py` | `Attempt`, `Wrap` shapes and nesting form |
| N10 | `tests/test_nodes_core_observability.py` | `Log`, `Measure` shapes |
| N11 | `tests/test_nodes_core_terminal.py` | `ResultWrite`, `ResultRead`, `Result`, `Return` shapes |
| N12 | `tests/test_run_state.py` | `State` and `FrozenState` read/write/snapshot behaviour |
| N13 | `tests/test_nodes_init.py` | `Node` union availability and node-package exports |
| P1 | `tests/test_primitives_ref.py` | `ref`, `state` constructors and reference-guide examples |
| P2 | `tests/test_primitives_bindings.py` | `let`, `mutate` constructors, variants, and errors |
| P3 | `tests/test_primitives_iteration.py` | `each`, `item`, `i` constructors and example shapes |
| P4 | `tests/test_primitives_conditionals.py` | `when`, `skip_if`, `throw` variants and normalization |
| P5 | `tests/test_primitives_transform.py` | `transform`, `call` variants and kwargs ordering |
| P6 | `tests/test_primitives_control_flow.py` | `loop`, `until`, `repeat` variants |
| P7 | `tests/test_primitives_parallel.py` | `parallel` branch normalization and default policy |
| P8 | `tests/test_primitives_fault_tolerance.py` | `attempt`, `use` variants and nested wrap order |
| P9 | `tests/test_primitives_observability.py` | `log`, `warn`, `error`, `measure` constructors |
| P10 | `tests/test_primitives_terminal.py` | `result`, `return_` overloads and invalid forms |
| P11 | `tests/test_run_api.py` | `Context`, `RunSummary`, and stubbed `run`/`validate`/`describe` |
| P12 | `tests/test_public_imports.py` | `pipio`, `pipio.primitives`, `pipio.errors`, `pipio.behaviors`, `pipio.fault`, `pipio.run` import surface |

---

# Part 1 — Nodes

---

## N1 — Foundation
*GT-1 rows: 32–44 (all exceptions, WrapHandler, behavior factories, Halt, Continue)*

**Goal:** create the module skeleton and all supporting non-node files.

Create all files empty first, then implement the following.

### `fault.py`

```python
class Halt:
    """Any branch failure halts all parallel branches."""

class Continue:
    """All branches run; errors collected and re-raised at join."""
```

### `errors.py`

```python
class PipelineError(Exception):
    def __init__(self, message="", summary=None, cause=None):
        super().__init__(message)
        self.summary = summary
        self.cause = cause

class RetryableError(Exception): ...
class RateLimitError(RetryableError): ...
class NotFoundError(Exception): ...
class NonRecoverableError(Exception): ...
class ParallelStateConflict(Exception): ...
```

`ParallelStateConflict` is raised when two parallel branches write to the same scalar
state key. It lives in `errors.py` alongside the other exception types.

### `behaviors.py`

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

**Depends on:** nothing

### Test coverage

- `Halt` and `Continue` are importable, distinct classes, and exported from `pipio.fault`
- `PipelineError` stores `.summary` and `.cause`
- `RateLimitError` subclasses `RetryableError`
- `ParallelStateConflict` is importable from `pipio.errors`
- Stub behavior instances satisfy `isinstance(obj, WrapHandler)`
- `timeout`, `trace`, `throttle`, and `circuit_breaker` preserve constructor payload on the returned stub objects

---

## N2 — `ref` nodes
*GT-1 rows: 45 `Ref`, 46 `RefSet`, 47 `Predicate`, 48 `BinaryPredicate`, 49 `StateRead`*

**File:** `nodes/ref.py`

**Rule:** this file imports nothing from `nodes/core.py` at module level. The one
exception is `Ref.set()`, which imports `Mutate` inside the method body to avoid a
circular dependency.

### `Ref`

```python
@dataclass(frozen=True)
class Ref:
    name: str
    path: tuple[str | int, ...] = ()
```

Required methods — define explicitly on the class body (`frozen=True` does not
prevent method definitions, only `__setattr__`):

| Method | Signature | Returns | Notes |
|---|---|---|---|
| `__getattr__` | `(self, key: str)` | `Ref` | `Ref(self.name, self.path + (key,))` — guard `key.startswith("_")` |
| `__getitem__` | `(self, key: str \| int)` | `Ref` | `Ref(self.name, self.path + (key,))` |
| `__eq__` | `(self, other)` | `Predicate` | `op="=="` — not `bool` |
| `__ne__` | `(self, other)` | `Predicate` | `op="!="` |
| `__lt__` | `(self, other)` | `Predicate` | `op="<"` |
| `__le__` | `(self, other)` | `Predicate` | `op="<="` |
| `__gt__` | `(self, other)` | `Predicate` | `op=">"` |
| `__ge__` | `(self, other)` | `Predicate` | `op=">="` |
| `__and__` | `(self, other)` | `BinaryPredicate` | `op="&"` |
| `__or__` | `(self, other)` | `BinaryPredicate` | `op="\|"` |
| `__hash__` | `(self)` | `int` | `hash((self.name, self.path))` — required because `__eq__` is overridden |
| `set` | `(self, fn)` | `Mutate` | imports `Mutate` inside method body |

### `RefSet`

```python
@dataclass(frozen=True)
class RefSet:
    target: Ref
    fn: Any
```

Produced when `.set()` is called after index access: `ref("x")[key].set(fn)`.
Runner treats `RefSet` identically to `Mutate`.

### `Predicate`

```python
@dataclass(frozen=True)
class Predicate:
    ref: Any   # Ref | StateRead
    op: str    # "==" | "!=" | "<" | "<=" | ">" | ">="
    value: Any
```

Required methods:

| Method | Returns |
|---|---|
| `__and__(self, other)` | `BinaryPredicate(self, "&", other)` |
| `__or__(self, other)` | `BinaryPredicate(self, "\|", other)` |
| `__hash__(self)` | `hash((self.ref, self.op))` — value excluded as it may not be hashable |

### `BinaryPredicate`

```python
@dataclass(frozen=True)
class BinaryPredicate:
    left: Any   # Ref | Predicate | BinaryPredicate | StateRead
    op: str     # "&" | "|"
    right: Any  # Ref | Predicate | BinaryPredicate | StateRead
```

Required methods:

| Method | Returns |
|---|---|
| `__and__(self, other)` | `BinaryPredicate(self, "&", other)` |
| `__or__(self, other)` | `BinaryPredicate(self, "\|", other)` |

### `StateRead`

```python
@dataclass(frozen=True)
class StateRead:
    key: str
    path: tuple[str | int, ...] = ()
```

Mirrors `Ref` exactly. Same methods: `__getattr__`, `__getitem__`, all six comparison
operators, `__and__`, `__or__`, `__hash__`. No `.set()` — `StateRead` is read-only.
`__getattr__` guard: raise `AttributeError` for names starting with `_`.

**Depends on:** N1

### Test coverage

- `Ref("x").a.b` appends path segments in order
- `Ref("x")[0]` and `Ref("x")["k"]` append index/key path segments
- `Ref` comparison operators return `Predicate`, not `bool`
- `Ref` boolean combinators return `BinaryPredicate`
- `hash(Ref(...))` uses `(name, path)` and remains stable
- `Ref.__getattr__` rejects private names beginning with `_`
- `Ref.set(fn)` imports `Mutate` lazily and returns `Mutate(target=self, fn=fn)`
- `StateRead` mirrors `Ref` path, comparison, combinator, and hash behaviour
- `StateRead` has no `.set()` write form
- The reference-guide examples for `state("key")`, `state("key").attr`, `state("key")[0]`, and predicate chaining all build the documented node shapes

---

## N3 — Binding nodes
*GT-1 rows: 50 `Binding`, 51 `BindingBlock`, 52 `SideEffect`, 53 `Mutate`*

**File:** `nodes/core.py` — top of file

```python
@dataclass(frozen=True)
class Binding:
    name: str
    fn: Any

@dataclass(frozen=True)
class BindingBlock:
    bindings: tuple["Binding", ...]

@dataclass(frozen=True)
class SideEffect:
    fn: Any

@dataclass(frozen=True)
class Mutate:
    target: "Ref"
    fn: Any
```

**Depends on:** N2 (`Ref` imported from `nodes/ref.py`)

---

## N4 — Iteration nodes
*GT-1 rows: 54 `Each`, 55 `CurrentItem`, 56 `CurrentIndex`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class Each:
    source: Any   # str | Ref | StateRead
    steps: tuple

@dataclass(frozen=True)
class CurrentItem:
    pass

@dataclass(frozen=True)
class CurrentIndex:
    pass
```

`CurrentItem` requires `__getattr__` to support `item().attr` syntax used in `call`:

```python
# from v3.3 line 669:
call(rename_column, from_=item().source, to=item().target)
```

`CurrentItem.__getattr__` must return a node that the runner can resolve as
"attribute of current item". Use `Ref` with a sentinel name:

```python
def __getattr__(self, key: str) -> "Ref":
    if key.startswith("_"):
        raise AttributeError(key)
    # Returns Ref("__item__", (key,)) — runner recognises __item__ as current item
    from pipio.nodes.ref import Ref
    return Ref("__item__", (key,))
```

`CurrentIndex` has no `__getattr__` — index access is always scalar.

**Depends on:** N2, N3

---

## N5 — Conditional nodes
*GT-1 rows: 57 `WhenClause`, 58 `When`, 59 `SkipIf`, 60 `Throw`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class WhenClause:
    condition: Any   # str | Ref | Predicate | BinaryPredicate | StateRead | type
    steps: tuple

@dataclass(frozen=True)
class When:
    conditions: tuple["WhenClause", ...]
    otherwise: tuple | None = None

@dataclass(frozen=True)
class SkipIf:
    condition: Any
    step: Any   # Node | tuple[Node, ...]

@dataclass(frozen=True)
class Throw:
    error: Any   # Exception instance or class
```

**Depends on:** N2, N3, N4

---

## N6 — Transform nodes
*GT-1 rows: 61 `BoundFn`, 62 `Transform`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class BoundFn:
    fn: Any
    kwargs: tuple[tuple[str, Any], ...]   # sorted key-value pairs

@dataclass(frozen=True)
class Transform:
    source: Any    # str | Callable
    steps: tuple   # Callable | BoundFn | Each | When
```

**Depends on:** N2–N5

---

## N7 — Control flow nodes
*GT-1 rows: 63 `Loop`, 64 `Until`, 65 `Repeat`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class Loop:
    condition: Any   # str | Ref | Predicate | BinaryPredicate | StateRead
    steps: tuple

@dataclass(frozen=True)
class Until:
    condition: Any
    steps: tuple

@dataclass(frozen=True)
class Repeat:
    count: Any   # int | str | Callable
    steps: tuple
```

**Depends on:** N2–N6

---

## N8 — Composition nodes
*GT-1 rows: 66 `Parallel`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class Parallel:
    branches: tuple[tuple, ...]
    on_error: type   # Halt | Continue
```

**Depends on:** N1 (`Halt`, `Continue`), N2–N7

---

## N9 — Fault tolerance nodes
*GT-1 rows: 67 `Attempt`, 68 `Wrap`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class Attempt:
    step: Any
    otherwise: Any   # Node | When | type | Exception | None

@dataclass(frozen=True)
class Wrap:
    handler: Any   # WrapHandler
    step: Any      # Node | tuple[Node, ...]
```

**Depends on:** N1 (`WrapHandler`), N2–N8

---

## N10 — Observability nodes
*GT-1 rows: 69 `Log`, 70 `Measure`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class Log:
    template: str
    level: str = "INFO"   # "INFO" | "WARNING" | "ERROR"

@dataclass(frozen=True)
class Measure:
    label: str
    steps: tuple
```

**Depends on:** N2–N9

---

## N11 — Terminal nodes
*GT-1 rows: 71 `ResultWrite`, 72 `ResultRead`, 73 `Result`, 74 `Return`*

**File:** `nodes/core.py`

```python
@dataclass(frozen=True)
class ResultWrite:
    key: str
    source: Any   # str | Ref | StateRead | Callable

@dataclass(frozen=True)
class ResultRead:
    key: str

@dataclass(frozen=True)
class Result:
    writes: tuple["ResultWrite", ...]

@dataclass(frozen=True)
class Return:
    outputs: Any = None   # None | tuple[str | dict, ...]
```

**Depends on:** N2–N10

---

## N12 — `State` and `FrozenState`
*GT-1 rows: 30 `State`, 31 `FrozenState`*

**File:** `run.py`

These are plain classes — not dataclasses, not nodes.

### `FrozenState`

Read-only dict wrapper returned by `State.snapshot()` and on `summary.state`.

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

### `State`

Mutable accumulator. Step functions receive this by declaring `state` as a parameter.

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
        """Atomic read-modify-write."""
        self._data[key] = fn(self._data.get(key))

    def append(self, key: str, value: Any) -> None:
        """Atomic list append — parallel-safe."""
        if key not in self._data:
            self._data[key] = []
        self._data[key].append(value)

    def increment(self, key: str, n: int = 1) -> None:
        """Atomic integer accumulation — parallel-safe."""
        self._data[key] = self._data.get(key, 0) + n

    def snapshot(self) -> FrozenState:
        """Runner calls this. Step functions never call this directly."""
        return FrozenState(self._data)
```

**Depends on:** N1

---

## N13 — `Node` union
*GT-1 row: 75 `Node`*

**File:** `nodes/__init__.py`

Written last, after all node classes are imported.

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
from pipio.nodes.ref import Ref, RefSet, Predicate, BinaryPredicate, StateRead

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

`Node` is a type hint only — no runtime behaviour, no `isinstance` contract.

**Depends on:** N2–N12 (all nodes must exist)

---

# Part 2 — Primitives

All primitive constructor functions accept `list` from callers for `steps` arguments
and convert to `tuple` internally. None execute anything — they only return nodes.

---

## P1 — `ref` primitives
*GT-1 rows: 2 `ref`, 4 `state`*

**File:** `primitives/ref.py`

```python
from pipio.nodes.ref import Ref, StateRead

def ref(name: str) -> Ref:
    """
    Start a ref expression from a binding name.
    Use when you need attribute access, index access, comparison predicates,
    boolean combinators, or .set() path writes.
    Use a plain string when a primitive only needs the binding name.
    """
    return Ref(name=name, path=())


def state(key: str) -> StateRead:
    """
    Read from the run-wide state accumulator in a pipeline expression.
    Always use state() rather than ref("state") — ref() resolves bindings first
    and will shadow the accumulator if any step produced a binding named "state".
    Read-only in pipeline expressions — mutation happens in step functions only.
    """
    return StateRead(key=key, path=())
```

**Depends on:** N2

---

## P2 — Binding primitives
*GT-1 rows: 1 `let`, 3 `mutate`*

**File:** `primitives/core.py`

### `let`

```python
def let(**kwargs) -> Binding | BindingBlock | SideEffect:
    """
    Introduce one or more named values into the pipeline.

    let(name=fn)              → Binding
    let(name=fn, name2=fn2)   → BindingBlock (preserves insertion order)
    let(_=fn)                 → SideEffect (return value discarded)

    Note: a bare callable in a pipeline list is shorthand for let(_=fn).
    That normalisation happens at runner level, not here.
    """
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

### `mutate`

```python
def mutate(target: Ref, fn) -> Mutate:
    """
    Write to a path on an existing bound object. Signals deliberate impurity.
    mutate(ref("x").attr, fn) and ref("x").attr.set(fn) produce the same node.
    Prefer mutate() at pipeline level; .set() in transform chains or each bodies.
    """
    return Mutate(target=target, fn=fn)
```

**Depends on:** N3, P1

---

## P3 — Iteration primitives
*GT-1 rows: 5 `each`, 6 `item`, 7 `i`*

**File:** `primitives/core.py`

### `each`

```python
def each(source, steps: list) -> Each:
    """
    Iterate over a collection. source may be a binding name string, Ref, or StateRead.
    each is a scope boundary — bindings inside do not survive the iteration.
    return_ inside each acts as break, not pipeline exit.
    """
    return Each(source=source, steps=tuple(steps))
```

### `item`

```python
def item() -> CurrentItem:
    """
    Current iteration value. Only meaningful inside each.
    Inject by name (declare item as a step function parameter) or pass via call().
    item().attr is supported for attribute access on the current item.
    """
    return CurrentItem()
```

### `i`

```python
def i() -> CurrentIndex:
    """
    Current iteration index (zero-based). Only meaningful inside each.
    Inject by name or pass via call().
    """
    return CurrentIndex()
```

**Depends on:** N4, P1

---

## P4 — Conditional primitives
*GT-1 rows: 8 `when`, 9 `skip_if`, 10 `throw`*

**File:** `primitives/core.py`

### `when`

Three call shapes. Constructor detects by argument structure.

```python
def when(*args, otherwise=None) -> When:
    """
    Conditional branch. Not a scope boundary — return_ inside exits the enclosing
    pipeline (same as return inside a Python if block).

    Shape 1 — single condition:
        when("flag", [...steps])
        when(ref("x") > 0, [...steps], otherwise=[...])
        when(ref("x") & ref("y"), [...steps])
        when("flag", single_callable)   # inside transform — single step, not list

    Shape 2 — multi-condition, first match wins:
        when(
            (ref("mode") == "full",  [...steps]),
            (ref("mode") == "delta", [...steps]),
            otherwise=[...],
        )

    when inside attempt accepts exception classes as conditions (shape 2).
    Same When node — no structural difference.
    """
    otherwise_tuple = tuple(otherwise) if isinstance(otherwise, list) else otherwise

    # Shape 2 — all positional args are (condition, steps) tuple pairs
    if args and all(isinstance(a, tuple) and len(a) == 2 for a in args):
        clauses = tuple(
            WhenClause(
                condition=cond,
                steps=tuple(steps) if isinstance(steps, list) else (steps,),
            )
            for cond, steps in args
        )
        return When(conditions=clauses, otherwise=otherwise_tuple)

    # Shape 1 — first arg is the condition
    condition = args[0]
    steps_raw = args[1] if len(args) > 1 else []
    steps = tuple(steps_raw) if isinstance(steps_raw, list) else (steps_raw,)
    return When(
        conditions=(WhenClause(condition=condition, steps=steps),),
        otherwise=otherwise_tuple,
    )
```

### `skip_if`

```python
def skip_if(condition, step) -> SkipIf:
    """
    Skip step if condition is true. Shorthand for when with no otherwise.
    step may be a single node or a list of nodes.
    """
    return SkipIf(
        condition=condition,
        step=tuple(step) if isinstance(step, list) else step,
    )
```

### `throw`

```python
def throw(error) -> Throw:
    """
    Raise a named exception from within a when branch.
    error may be an exception class or instance.
    Instance messages may contain {binding} placeholders resolved at runtime.
    Only meaningful inside a when branch. Always raises — does not return.
    """
    return Throw(error=error)
```

**Depends on:** N5, P1

---

## P5 — Transform primitives
*GT-1 rows: 11 `transform`, 12 `call`*

**File:** `primitives/core.py`

### `transform`

```python
def transform(source, *steps) -> Transform:
    """
    Thread a value through a chain of steps. Must always be used inside let().
    source is a binding name string (Form 1) or a callable (Form 2).
    steps may be: plain callables, BoundFn, Each, When.
    Threaded value is passed as first positional arg to each step (runner concern).
    """
    return Transform(source=source, steps=tuple(steps))
```

### `call`

```python
def call(fn, **kwargs) -> BoundFn:
    """
    Fix keyword arguments at pipeline definition time. Runner injects remaining
    parameters by name. Inside transform, threaded value still passed as first arg.
    kwargs sorted to ensure consistent order and hashability.
    """
    return BoundFn(fn=fn, kwargs=tuple(sorted(kwargs.items())))
```

**Depends on:** N6, P1, P3

---

## P6 — Control flow primitives
*GT-1 rows: 13 `loop`, 14 `until`, 15 `repeat`*

**File:** `primitives/core.py`

### `loop`

```python
def loop(condition, steps: list) -> Loop:
    """
    Repeat while condition is truthy.
    condition may be string, Ref, Predicate, BinaryPredicate, or StateRead.
    The condition binding must be updated inside the body to avoid infinite loops.
    """
    return Loop(condition=condition, steps=tuple(steps))
```

### `until`

```python
def until(condition, steps: list) -> Until:
    """
    Repeat until condition becomes truthy. Inverse of loop.
    Same condition types as loop.
    """
    return Until(condition=condition, steps=tuple(steps))
```

### `repeat`

```python
def repeat(count, steps: list) -> Repeat:
    """
    Repeat a fixed number of times.
    count may be int literal, string binding name, or callable — stored as-is.
    Runner resolves count at execution time.
    """
    return Repeat(count=count, steps=tuple(steps))
```

**Depends on:** N7, P1

---

## P7 — Composition primitives
*GT-1 rows: 16 `parallel`*

**File:** `primitives/core.py`

### `parallel`

```python
def parallel(*branches, on_error=Halt) -> Parallel:
    """
    Run branches concurrently using ctx.executor.
    Bindings do not survive the join — use state inside branches for values needed after.
    on_error=Halt: any failure cancels all branches (default).
    on_error=Continue: all branches run, errors collected and re-raised at join.
    """
    return Parallel(
        branches=tuple(tuple(b) for b in branches),
        on_error=on_error,
    )
```

**Depends on:** N1 (`Halt`), N8, P1

---

## P8 — Fault tolerance primitives
*GT-1 rows: 17 `attempt`, 18 `use`*

**File:** `primitives/core.py`

### `attempt`

```python
def attempt(step, otherwise=None) -> Attempt:
    """
    Wrap a step with error recovery. otherwise stored as-is — no normalisation.
    otherwise may be: a step node, a When node (for multi-branch recovery),
    an exception class, an exception instance, or None.
    """
    return Attempt(step=step, otherwise=otherwise)
```

### `use`

```python
def use(behaviors, step) -> Wrap:
    """
    Attach one or more WrapHandler behaviors to a step or block.
    Multiple behaviors nest innermost-first:
        use([b1, b2], step) → Wrap(b1, Wrap(b2, step))
    b1 is outermost (runs first before, last after). b2 closest to step.
    step may be a single node or a list — list is converted to tuple.
    """
    if not isinstance(behaviors, (list, tuple)):
        behaviors = [behaviors]
    result = tuple(step) if isinstance(step, list) else step
    for behavior in reversed(behaviors):
        result = Wrap(handler=behavior, step=result)
    return result
```

**Depends on:** N1 (`WrapHandler`), N9, P1, P4

---

## P9 — Observability primitives
*GT-1 rows: 19 `log`, 20 `warn`, 21 `error`, 22 `measure`*

**File:** `primitives/core.py`

```python
def log(template: str) -> Log:
    """Emit INFO message. {binding} and {binding.attr} placeholders resolved at runtime."""
    return Log(template=template, level="INFO")

def warn(template: str) -> Log:
    """
    Emit WARNING message.
    Note: any log primitive inside an attempt otherwise branch is emitted as ERROR
    regardless of the variant used — runner concern.
    """
    return Log(template=template, level="WARNING")

def error(template: str) -> Log:
    """Emit ERROR message."""
    return Log(template=template, level="ERROR")

def measure(label: str, steps: list) -> Measure:
    """Time a block of steps. measure blocks can be nested."""
    return Measure(label=label, steps=tuple(steps))
```

**Depends on:** N10, P1

---

## P10 — Terminal primitives
*GT-1 rows: 23 `result`, 24 `return_`*

**File:** `primitives/core.py`

### `result`

```python
def result(*args) -> Result | ResultRead:
    """
    Declare pipeline outputs (write) or read from the result namespace (read).
    result does NOT stop execution — use return_ for that.
    Second write to the same key raises at plan time where detectable (runner concern).

    Write forms:
        result("key", ref("x"))       explicit key, Ref source
        result("key", state("x"))     explicit key, StateRead source
        result("key", "binding")      explicit key, string source
        result("key", step_fn)        explicit key, callable source
        result(ref("x"))              key inferred from ref.name
        result(state("x"))            key inferred from StateRead.key
        result({"df": "enriched_df"}) dict form — multiple outputs
        result(("df", "enriched_df"), ("count", "record_count"))  tuple pair form

    Read form:
        result("x")    single string arg — reads result["x"]
    """
    # Read form — single string
    if len(args) == 1 and isinstance(args[0], str):
        return ResultRead(key=args[0])

    # Single Ref — infer key from ref.name
    if len(args) == 1 and isinstance(args[0], Ref):
        return Result(writes=(ResultWrite(key=args[0].name, source=args[0]),))

    # Single StateRead — infer key from StateRead.key
    if len(args) == 1 and isinstance(args[0], StateRead):
        return Result(writes=(ResultWrite(key=args[0].key, source=args[0]),))

    # Dict form
    if len(args) == 1 and isinstance(args[0], dict):
        return Result(writes=tuple(
            ResultWrite(k, v) for k, v in args[0].items()
        ))

    # Explicit key + source (two args, first is string)
    if len(args) == 2 and isinstance(args[0], str):
        return Result(writes=(ResultWrite(key=args[0], source=args[1]),))

    # Tuple pair form — result(("df", "enriched_df"), ("count", "record_count"))
    if all(isinstance(a, tuple) and len(a) == 2 for a in args):
        return Result(writes=tuple(ResultWrite(k, v) for k, v in args))

    raise ValueError(f"result() called with unrecognised arguments: {args}")
```

### `return_`

```python
def return_(*args) -> Return:
    """
    Stop execution and exit current scope. Scope-aware:
        pipeline level       → exits pipeline entirely
        inside each          → acts as break; outer pipeline continues
        inside when          → exits branch; outer pipeline continues
        inside each in transform → exits inner each only; chain continues
    """
    if not args:
        return Return(outputs=None)
    return Return(outputs=args)
```

**Depends on:** N11, P1

---

## P11 — `Context` and `run.py` stubs
*GT-1 rows: 25 `Context`, 26 `run`, 27 `validate`, 28 `describe`, 29 `RunSummary`*
*GT-10 coverage table in `00_ground_tables.md`*

**File:** `run.py`

### `RunSummary`

Stub only. The runner populates this — construction layer only needs the shape.

```python
@dataclass(frozen=True)
class RunSummary:
    status: str = ""         # "complete" | "partial" | "failed"
    succeeded: bool = False
    duration: float = 0.0
    steps: tuple = ()        # execution trace
    errors: tuple = ()       # collected errors
    manifest: dict = field(default_factory=dict)
    state: Any = None        # FrozenState snapshot
```

### `Context`

```python
@dataclass(frozen=True)
class Context:
    # Framework-provided minimum fields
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

Field values may be callables — stored as-is. Lazy resolution is runner concern.
`frozen=True` — cannot be mutated after construction.
Open-ended — users add their own flat fields.

### Stubs

```python
def run(pipeline, ctx: Context):
    raise NotImplementedError("run() is not yet implemented")

def validate(pipeline, ctx: Context):
    raise NotImplementedError("validate() is not yet implemented")

def describe(pipeline):
    raise NotImplementedError("describe() is not yet implemented")
```

**Depends on:** N12

---

## P12 — Wire up `__init__` files
*GT-11 (`pipio/__init__.py`) and GT-12 (`primitives/__init__.py`) in `00_ground_tables.md`*

### `primitives/__init__.py`

```python
from pipio.primitives.ref import ref, state
from pipio.primitives.core import (
    let, mutate,
    each, item, i,
    when, skip_if, throw,
    transform, call,
    loop, until, repeat,
    parallel,
    attempt, use,
    log, warn, error, measure,
    result, return_,
)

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

### `pipio/__init__.py`

```python
from pipio.primitives import (
    ref, state,
    let, mutate,
    each, item, i,
    when, skip_if, throw,
    transform, call,
    loop, until, repeat,
    parallel,
    attempt, use,
    log, warn, error, measure,
    result, return_,
)
from pipio.errors import (
    PipelineError,
    RetryableError, RateLimitError,
    NotFoundError, NonRecoverableError,
    ParallelStateConflict,
)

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
    "PipelineError", "RetryableError", "RateLimitError",
    "NotFoundError", "NonRecoverableError", "ParallelStateConflict",
]
```

Does **not** re-export: `pipio.behaviors`, `pipio.fault`, `pipio.run`, `pipio.nodes` —
these are imported directly by users from their respective modules.

**Depends on:** P1–P11, N13
