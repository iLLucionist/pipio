# pipio — Audit Note For Implemented Subset

This note records the spec-backed audit for the currently implemented subset only:

- `N1` through `N5`
- `P1` through `P4`

It is not a claim about later phases.

---

## Docs Checked

The implemented subset was re-checked against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

The reference was re-read in chunks covering:

- foundation and value primitives
- `ref`, `mutate`, `state`
- iteration: `each`, `item`, `i`
- conditionals: `when`, `skip_if`, `throw`

---

## Code And Tests Covered

Implemented modules:

- `src/pipio/fault.py`
- `src/pipio/errors.py`
- `src/pipio/behaviors.py`
- `src/pipio/nodes/ref.py`
- `src/pipio/nodes/core.py`
- `src/pipio/primitives/ref.py`
- `src/pipio/primitives/core.py`
- `src/pipio/nodes/__init__.py`
- `src/pipio/primitives/__init__.py`
- `src/pipio/__init__.py`

Audit test modules:

- `tests/test_foundation.py`
- `tests/test_nodes_ref.py`
- `tests/test_nodes_core_bindings.py`
- `tests/test_nodes_core_iteration.py`
- `tests/test_nodes_core_conditionals.py`
- `tests/test_primitives_ref.py`
- `tests/test_primitives_bindings.py`
- `tests/test_primitives_iteration.py`
- `tests/test_primitives_conditionals.py`
- `tests/test_public_imports.py`

---

## Checklist-To-Test Mapping

### `N1`

- fault markers, exception classes, behavior factories, protocol shape, and module exports are covered in `tests/test_foundation.py`

### `N2`

- `Ref`, `Predicate`, `BinaryPredicate`, `StateRead`, and `RefSet` shapes are covered in `tests/test_nodes_ref.py`
- `ref()` and `state()` constructor forms and reference examples are covered in `tests/test_primitives_ref.py`
- index-path `.set()` now produces `RefSet`, matching the implementation docs and ground tables

### `N3`

- `Binding`, `BindingBlock`, `SideEffect`, and `Mutate` shapes are covered in `tests/test_nodes_core_bindings.py`
- `let()` and `mutate()` constructor variants are covered in `tests/test_primitives_bindings.py`

### `N4`

- `Each`, `CurrentItem`, and `CurrentIndex` shapes are covered in `tests/test_nodes_core_iteration.py`
- `each()`, `item()`, and `i()` constructor variants are covered in `tests/test_primitives_iteration.py`

### `N5`

- `WhenClause`, `When`, `SkipIf`, and `Throw` shapes are covered in `tests/test_nodes_core_conditionals.py`
- `when()`, `skip_if()`, and `throw()` variants are covered in `tests/test_primitives_conditionals.py`

### Public Wiring

- current top-level exports, primitive exports, node exports, and non-reexports are covered in `tests/test_public_imports.py`

---

## Fixes Made During Audit

- `StateRead` now rejects `.set` instead of letting it become a bogus state path
- `CurrentItem.__getattr__` now uses the method-body import pattern described in the docs
- `ref("x")[key].set(fn)` now produces `RefSet`, matching the implementation docs and ground tables
- `Ref` no longer carries an extra hidden dataclass field; index-path detection now uses private key-marker subclasses so the public node shape stays `name` + `path` as documented
- missing operator and constructor variants from the implemented public API were added to the tests

## Audit Passes

- Pass 1 found real mismatches and missing coverage:
  - `StateRead.set` leak
  - `CurrentItem` import-style mismatch
  - missing `RefSet` behavior
  - missing variant coverage
- Pass 2 found another real mismatch:
  - `Ref` had gained an extra hidden dataclass field that was not part of the documented public shape
- Pass 3 reran the docs/code/tests comparison with no further implementation changes needed

---

## Current Conclusion

For the implemented subset only, code, tests, exports, and ground-table rows have been checked against the docs listed above. The final audit pass completed without further changes.

Still out of scope for this audit:

- any phase after `N5`
- any primitive phase after `P4`
- `run.py`, `Context`, `State`, `FrozenState`, `RunSummary`
- runner behavior, injection, execution, and fault-routing semantics
