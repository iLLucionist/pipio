# pipio — Audit Note For Fault Tolerance Batch

This note records the spec-backed audit for:

- `N9`
- `P8`

It is not a claim about later phases.

---

## Docs Checked

This batch was checked against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

The reference was re-read in the fault-tolerance chunk covering:

- `attempt`
- `use`
- `when` with exception-class conditions inside `attempt`
- behavior wrapping order

---

## Code And Tests Covered

Implemented modules:

- `src/pipio/nodes/core.py`
- `src/pipio/primitives/core.py`
- `src/pipio/nodes/__init__.py`
- `src/pipio/primitives/__init__.py`
- `src/pipio/__init__.py`

Audit test modules:

- `tests/test_nodes_core_fault_tolerance.py`
- `tests/test_primitives_fault_tolerance.py`
- `tests/test_public_imports.py`

---

## Checklist-To-Test Mapping

### `N9`

- `Attempt` frozen dataclass shape is covered in `tests/test_nodes_core_fault_tolerance.py`
- `Attempt.otherwise` forms for node, `When`, exception class, exception instance, and `None` are covered in `tests/test_nodes_core_fault_tolerance.py`
- `Wrap` frozen dataclass shape is covered in `tests/test_nodes_core_fault_tolerance.py`
- `Wrap.step` as single node and tuple block is covered in `tests/test_nodes_core_fault_tolerance.py`

### `P8`

- `attempt(..., otherwise=step)` is covered in `tests/test_primitives_fault_tolerance.py`
- `attempt(..., otherwise=ExceptionClass)` is covered in `tests/test_primitives_fault_tolerance.py`
- `attempt(..., otherwise=ExceptionInstance)` is covered in `tests/test_primitives_fault_tolerance.py`
- `attempt(..., otherwise=when(...))` is covered in `tests/test_primitives_fault_tolerance.py`
- `use(single_behavior, step)` is covered in `tests/test_primitives_fault_tolerance.py`
- `use([b1, b2], step)` wrap nesting order is covered in `tests/test_primitives_fault_tolerance.py`
- `use(single_behavior, [steps])` tuple normalization is covered in `tests/test_primitives_fault_tolerance.py`
- `use([b1, b2], [steps])` nested block wrapping is covered in `tests/test_primitives_fault_tolerance.py`
- public export wiring for `attempt` and `use` is covered in `tests/test_public_imports.py`

---

## Audit Passes

- Pass 1 found test-contract mismatches:
  - tests compared exception instances by structural equality instead of preserving the same instance
  - tests compared behavior handler stubs by structural equality instead of preserving the same handler object
- Those tests were corrected to match the documented contract of storing values as-is
- Pass 2 compared the docs, code, exports, tests, and ground tables again and completed cleanly with no further changes needed

---

## Current Conclusion

For `N9` and `P8`, the implemented code, tests, exports, and coverage ledgers match the docs checked above. The final audit pass completed without further changes.
