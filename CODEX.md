# CODEX.md

This file tells Codex how to work in this repository.

## Source Of Truth

For the current construction-layer work, treat these docs as the implementation spec:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/02_file_structure.md`
- `docs/03_implementation_checklist.md`
- `docs/00_ground_tables.md`

If the docs disagree:

1. `pipio_primitives_reference_v3_3.md` is the semantic source of truth
2. `01_implementation_phases.md`, `02_file_structure.md`, and `03_implementation_checklist.md` define the concrete implementation contract for the current phase
3. `00_ground_tables.md` is the coverage ledger

Do not invent behavior beyond what these docs establish.

## Implementation Style

- Prefer direct, literal implementations over clever abstractions
- Match documented constructor shapes exactly
- Keep the construction layer pure: primitives build nodes, they do not execute
- Use frozen dataclasses for nodes when the docs say they are nodes
- Use tuples internally for stored collections
- Preserve the documented import boundaries and avoid circular imports
- Add concise docstrings where they clarify intent, but do not pad obvious code

## Docstrings And Comments

- Use brief docstrings that clarify intent, not boilerplate that restates the name
- Keep docstrings short, direct, and readable
- Favor one or two crisp sentences over long explanations
- For tests, every test should have a short docstring stating the contract it checks
- Keep comments rare and purposeful
- Do not narrate obvious code line by line
- Add comments only when they explain a non-obvious constraint, boundary, or design choice from the docs

## Unit Test Standard

We want spec-backed confidence, not smoke-test confidence.

For every implemented phase:

1. Map every implemented checklist bullet to at least one unit test
2. Map every implemented reference example that is meaningful at construction time to at least one unit test
3. Note any implemented bullet or example that is still uncovered, then add the missing tests before calling the phase done
4. Do not claim complete coverage unless the implemented subset has been audited against the docs

Coverage claims must be explicit. Before saying a phase or implemented subset is complete, perform a checklist-to-test audit against:

- `docs/pipio_primitives_reference_v3_3.md`
- `docs/01_implementation_phases.md`
- `docs/03_implementation_checklist.md`
- any relevant rows in `docs/00_ground_tables.md`

Do this audit in chunks when the document is large. Do not rely on memory of an earlier read if the claim is "complete" or "checked." Re-open the relevant sections and verify them directly.

## What Good Tests Look Like Here

- Test public API shape and internal node shape
- Assert exact dataclass values, tuple normalization, stored fields, and exports
- Prefer structural equality over repr-string assertions
- Test variants and overloads explicitly
- Test negative cases where the docs specify them
- Keep tests small, readable, and close to the reference examples
- Give every test a short docstring

Weak tests are not enough. Avoid tests that only prove a symbol exists when the docs define a stronger contract.

## What Not To Test Yet

If a behavior is explicitly a runner concern, do not fake it in construction-layer tests.

Examples:

- execution order
- injection
- runtime branching behavior
- loop execution
- parallel join behavior
- fault routing at runtime
- strategy activation

For those, assert only the construction shape until the runner exists.

## Test Organization

Use pytest.

Split tests by phase or subsystem so failures point to the right contract boundary. Prefer files like:

- `tests/test_foundation.py`
- `tests/test_nodes_ref.py`
- `tests/test_nodes_core_bindings.py`
- `tests/test_primitives_ref.py`
- `tests/test_primitives_bindings.py`
- later phase-aligned files as implementation grows

Do not collapse unrelated phases into one large test module.

## Working Rule

When implementing a new phase:

1. read the relevant doc sections
2. implement only the current phase scope
3. add or strengthen tests for that exact scope
4. run the relevant test suite
5. audit the implemented work against all relevant docs
6. update the tracking docs
7. only then move to the next phase

If tests expose a mismatch between code and docs, fix the mismatch instead of weakening the test unless the docs are clearly wrong.

## Progress Tracking

Keep `docs/01_implementation_phases.md` updated as work lands.

- Update the phase table columns `Implemented`, `Unit Test`, and `Checked My Work`
- Mark only what is actually true in the repo right now
- Use `partial` when only part of a phase or wiring surface is complete
- Do not mark a phase `done` unless the code exists, the tests exist, and the work has been checked against the docs

Keep `docs/00_ground_tables.md` updated too.

- Mark the relevant GT coverage rows and per-file coverage rows as work is completed
- Do not mark a GT row done unless the code exists and the test coverage exists for that implemented contract
- Keep the decision log current when a real implementation choice is made that is not already obvious from the docs
- Prefer making `docs/00_ground_tables.md` complete and internally consistent instead of only touching the one row you just changed
- When you implement a new public symbol, update every affected coverage table and export table, not just the nearest one
- If a table is already stale for earlier completed work, fix it as part of the current pass instead of leaving known drift behind

## Checked My Work Means

`Checked My Work` is not a gut feeling. It means all of the following were done for the implemented subset:

1. the code was reread against the relevant sections of every applicable doc in `docs/`
2. the public API shape was checked against `pipio_primitives_reference_v3_3.md`
3. file placement, exports, and import boundaries were checked against `docs/02_file_structure.md`
4. checklist bullets were mapped to tests and any missing tests were added
5. ground-table rows and phase-tracking rows were updated to match the repo truth
6. the relevant test suite was run successfully

Do not mark `Checked My Work` as done if any of those are missing.

`Checked My Work` must stay `partial` if the audit pass finds anything that still needs to change in code, tests, exports, or tracking docs.

Only mark `Checked My Work` as `done` when an audit pass completes cleanly and finds no further fixes to make for that implemented phase or subset.

## Public API Exhaustiveness

For any implemented surface, assume the public API in `docs/pipio_primitives_reference_v3_3.md` must be matched exactly unless another doc narrows the current phase scope.

- Do not stop at “close enough”
- Check constructor variants, overloads, exported names, and example forms
- Check all documented variants for any symbol you claim to have implemented
- Check all public imports and re-exports that expose that symbol
- If part of a documented public API is intentionally deferred because the phase scope does not include it, leave it pending rather than approximating it
- When a phase claims to implement a public symbol, make sure it is exhaustive for that symbol within the phase scope

## Doc Audit Method

When verifying a completed batch, work through the docs deliberately:

1. identify the implemented symbols and affected modules
2. re-read the relevant reference sections in `pipio_primitives_reference_v3_3.md`
3. re-read the matching phase sections in `01_implementation_phases.md`
4. re-read the matching checklists in `03_implementation_checklist.md`
5. inspect the affected tables in `00_ground_tables.md`
6. compare code, tests, exports, and docs side by side

Do not mark the batch fully checked until that pass is complete.

If the audit finds any mismatch:

1. fix the mismatch
2. rerun the relevant tests
3. repeat the audit pass

Keep iterating until a full pass finds nothing else to change. Only that clean pass can move `Checked My Work` from `partial` to `done`.

## When Docs Disagree

If the docs conflict and the correct path is not obvious:

- prefer the semantic contract from `pipio_primitives_reference_v3_3.md`
- prefer the concrete build details from `01_implementation_phases.md`, `02_file_structure.md`, and `03_implementation_checklist.md`
- if the conflict would materially change the public API or implementation shape, pause and surface it instead of guessing silently
