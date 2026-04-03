# pipio — Audit Note For Union And Wiring Batch

This note records the spec-backed audit for:

- `N13`
- `P12`

It is not a claim about any runner implementation beyond the construction-layer scope.

---

## Docs Checked

This batch was checked against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

The reference and implementation docs were re-read in the final-surface chunk covering:

- `Node` as a type union only
- node-package re-exports
- top-level `pipio` re-exports
- `pipio.primitives` re-exports
- direct `pipio.run` imports
- explicit non-reexports for `behaviors`, `fault`, `run`, and `nodes`

---

## Code And Tests Covered

Implemented modules:

- `src/pipio/nodes/__init__.py`
- `src/pipio/__init__.py`
- `src/pipio/primitives/__init__.py`
- `src/pipio/run.py`

Audit test modules:

- `tests/test_nodes_init.py`
- `tests/test_public_imports.py`

---

## Checklist-To-Test Mapping

### `N13`

- `Node` containing every implemented node class is covered in `tests/test_nodes_init.py`
- `Node` as a type union only, with no extra exported node classes outside that union, is covered in `tests/test_nodes_init.py`
- node-package reexports matching the union surface are covered in `tests/test_nodes_init.py` and `tests/test_public_imports.py`

### `P12`

- top-level `pipio.__all__` primitive coverage is covered in `tests/test_public_imports.py`
- `pipio.primitives.__all__` coverage for all 24 primitives is covered in `tests/test_public_imports.py`
- top-level error reexports are covered in `tests/test_public_imports.py`
- explicit non-reexports for `behaviors`, `fault`, `run`, and `nodes` are covered in `tests/test_public_imports.py`
- `pipio.run.__all__` coverage is covered in `tests/test_public_imports.py`

---

## Audit Passes

- Pass 1 compared the docs, code, exports, tests, and ground tables for `N13` and `P12`
- Pass 1 completed cleanly with no further implementation changes needed

---

## Current Conclusion

For `N13` and `P12`, the implemented code, tests, exports, and coverage ledgers match the docs checked above. The final audit pass completed without changes.
