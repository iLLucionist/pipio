# pipio — Audit Note For Runtime Support Batch

This note records the spec-backed audit for:

- `N12`
- `P11`

It is not a claim about later phases.

---

## Docs Checked

This batch was checked against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

The reference was re-read in the runtime-support chunk covering:

- `Context`
- `RunSummary`
- `State`
- `FrozenState`
- `run`
- `validate`
- `describe`
- direct imports from `pipio.run`

---

## Code And Tests Covered

Implemented modules:

- `src/pipio/run.py`

Audit test modules:

- `tests/test_run_state.py`
- `tests/test_run_api.py`
- `tests/test_public_imports.py`

---

## Checklist-To-Test Mapping

### `N12`

- `FrozenState` copy-on-init shape is covered in `tests/test_run_state.py`
- `FrozenState` attribute reads, key reads, and immutability are covered in `tests/test_run_state.py`
- `State` attribute and method-style reads and writes are covered in `tests/test_run_state.py`
- `State.update`, `State.append`, and `State.increment` are covered in `tests/test_run_state.py`
- `State.snapshot()` returning `FrozenState` is covered in `tests/test_run_state.py`
- the documented shallow-copy snapshot behavior is covered in `tests/test_run_state.py`

### `P11`

- `RunSummary` frozen dataclass stub shape is covered in `tests/test_run_api.py`
- `Context` minimum fields and defaults are covered in `tests/test_run_api.py`
- `Context` accepts extra flat fields used by the v3.3 examples and stores lazy callables as-is in `tests/test_run_api.py`
- `Context` remains frozen after construction in `tests/test_run_api.py`
- `Context` default dicts and `State` instances stay isolated per instance in `tests/test_run_api.py`
- `run`, `validate`, and `describe` stub errors are covered in `tests/test_run_api.py`
- public export wiring for `pipio.run` is covered in `tests/test_public_imports.py`

---

## Audit Passes

- Pass 1 found two test-contract mismatches:
  - a test assumed `State.snapshot()` deep-copied nested lists, but the documented implementation only copies the outer dict
  - a test overclaimed private-attribute hiding beyond what the plain-class spec requires
- Those tests were corrected to match the documented contract
- Pass 2 compared the docs, code, exports, tests, and ground tables again and completed cleanly with no further changes needed

---

## Current Conclusion

For `N12` and `P11`, the implemented code, tests, exports, and coverage ledgers match the docs checked above. The final audit pass completed without further changes.
