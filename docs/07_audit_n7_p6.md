# pipio — Audit Note For Control Flow Batch

This note records the spec-backed audit for:

- `N7`
- `P6`

It is not a claim about later phases.

---

## Docs Checked

This batch was checked against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

The reference was re-read in the control-flow chunk covering:

- `loop`
- `until`
- `repeat`
- their documented condition and count forms

---

## Code And Tests Covered

Implemented modules:

- `src/pipio/nodes/core.py`
- `src/pipio/primitives/core.py`
- `src/pipio/nodes/__init__.py`
- `src/pipio/primitives/__init__.py`
- `src/pipio/__init__.py`

Audit test modules:

- `tests/test_nodes_core_control_flow.py`
- `tests/test_primitives_control_flow.py`
- `tests/test_public_imports.py`

---

## Checklist-To-Test Mapping

### `N7`

- `Loop` frozen dataclass shape is covered in `tests/test_nodes_core_control_flow.py`
- `Loop` condition forms for string, `Ref`, `Predicate`, `BinaryPredicate`, and `StateRead` are covered in `tests/test_nodes_core_control_flow.py`
- `Until` frozen dataclass shape is covered in `tests/test_nodes_core_control_flow.py`
- `Until` condition forms are covered in `tests/test_nodes_core_control_flow.py`
- `Repeat` frozen dataclass shape is covered in `tests/test_nodes_core_control_flow.py`
- `Repeat` count storage for int, string, and callable is covered in `tests/test_nodes_core_control_flow.py`

### `P6`

- `loop("has_more", [...])` is covered in `tests/test_primitives_control_flow.py`
- `loop(state("has_more"), [...])` is covered in `tests/test_primitives_control_flow.py`
- `loop(ref("count") > 0, [...])` is covered in `tests/test_primitives_control_flow.py`
- `until("sync_complete", [...])` is covered in `tests/test_primitives_control_flow.py`
- `until(state("sync_complete"), [...])` is covered in `tests/test_primitives_control_flow.py`
- `repeat(3, [...])` is covered in `tests/test_primitives_control_flow.py`
- `repeat("config.max_retries", [...])` is covered in `tests/test_primitives_control_flow.py`
- `repeat(compute_batch_count, [...])` is covered in `tests/test_primitives_control_flow.py`
- public export wiring for `loop`, `until`, and `repeat` is covered in `tests/test_public_imports.py`

---

## Audit Passes

- Pass 1 compared the docs, code, exports, tests, and ground tables for `N7` and `P6`
- Pass 1 completed cleanly with no further implementation changes needed

---

## Current Conclusion

For `N7` and `P6`, the implemented code, tests, exports, and coverage ledgers match the docs checked above. The final audit pass completed without changes.
