# pipio — Audit Note For Transform Batch

This note records the spec-backed audit for:

- `N6`
- `P5`

It is not a claim about later phases.

---

## Docs Checked

This batch was checked against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

The reference was re-read in the transform chunk covering:

- `transform`
- `call`
- `each` and `when` as valid `transform` steps
- `item()` and `item().attr` inside `call(...)` kwargs

---

## Code And Tests Covered

Implemented modules:

- `src/pipio/nodes/core.py`
- `src/pipio/primitives/core.py`
- `src/pipio/nodes/__init__.py`
- `src/pipio/primitives/__init__.py`
- `src/pipio/__init__.py`

Audit test modules:

- `tests/test_nodes_core_transform.py`
- `tests/test_primitives_transform.py`
- `tests/test_public_imports.py`

---

## Checklist-To-Test Mapping

### `N6`

- `BoundFn` frozen dataclass shape is covered in `tests/test_nodes_core_transform.py`
- sorted keyword-pair storage is covered in `tests/test_primitives_transform.py`
- `Transform` frozen dataclass shape is covered in `tests/test_nodes_core_transform.py`
- callable-source and string-source forms are covered in `tests/test_nodes_core_transform.py` and `tests/test_primitives_transform.py`
- mixed step storage for callables, `BoundFn`, `Each`, and `When` is covered in both transform test modules

### `P5`

- `transform("raw_df", ...)` is covered in `tests/test_primitives_transform.py`
- `transform(load_primary_df, ...)` is covered in `tests/test_primitives_transform.py`
- `call(fn, kwarg=value)` is covered in `tests/test_primitives_transform.py`
- `call(fn, kwarg=item())` is covered in `tests/test_primitives_transform.py`
- `call(fn, from_=item().source, to=item().target)` is covered in `tests/test_primitives_transform.py`
- public export wiring for `transform` and `call` is covered in `tests/test_public_imports.py`

---

## Audit Passes

- Pass 1 compared the docs, code, exports, tests, and ground tables for `N6` and `P5`
- Pass 1 completed cleanly with no further implementation changes needed

---

## Current Conclusion

For `N6` and `P5`, the implemented code, tests, exports, and coverage ledgers match the docs checked above. The final audit pass completed without changes.
