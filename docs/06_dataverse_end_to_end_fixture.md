# pipio — Dataverse End-to-End Fixture
*Canonical fixture-spec for a realistic nested `[]`-pipeline*

This document defines one concrete hypothetical Dataverse ingestion workflow that we
can use as an evolving fixture while `pipio` is implemented phase by phase.

It is a fixture-spec first, not a final runnable example. The goal is to keep one
stable, realistic pipeline shape that exercises the public DSL as it grows.

---

## Scenario Overview

We want one canonical pipeline for a real-world style data engineering job:

- extract 20 Dataverse tables through the OData API
- write raw JSON snapshots using `prefix + timestamp`
- read those JSON snapshots back into dataframes
- add ingestion metadata
- write raw delta tables to disk
- read raw delta tables back
- map, subset, and enrich the data
- write enriched delta tables to disk

This fixture is intentionally built from hypothetical plain Python functions. The
functions are domain-plausible, but they are only here to exercise the `pipio` DSL.

This is also a construction-layer fixture first. Until later phases are implemented,
parts of the pipeline remain intentionally non-executable or only partially expressible.

---

## Fixed Assumptions

- `entity_specs` is available from `Context` as a collection of 20 table definitions.
- `prefix`, `timestamp`, `base_path`, `raw_path`, and `enriched_path` are flat
  `Context` values.
- Dataverse extraction is modeled with hypothetical step functions only.
- Raw JSON snapshots, raw delta tables, and enriched delta tables are distinct stages.
- Per-entity processing is the main iteration boundary.
- Output contracts, execution semantics, and runtime fault handling are deferred until
  the relevant phases exist.
- The same fixture should stay stable over time: later phases extend it instead of
  replacing it with a different scenario.

---

## Hypothetical Step-Function Catalog

These function names are the stable vocabulary for this fixture. As the DSL grows, the
pipeline examples in this document should keep reusing these names instead of inventing
new ones.

### Discovery And Configuration

#### `get_entity_specs`

Purpose: return the 20 Dataverse table definitions that drive the run.

Injected parameters:
- `entity_specs`

#### `select_entity`

Purpose: normalize or validate the current `entity_spec` before extraction starts.

Injected parameters:
- `entity_spec`

#### `build_odata_url`

Purpose: build the OData URL for the current entity, including column projection and
future pagination inputs.

Injected parameters:
- `entity_spec`
- `base_path`

### Extraction

#### `fetch_odata_pages`

Purpose: fetch OData payload pages for the current entity.

Injected parameters:
- `odata_url`
- `entity_spec`

#### `flatten_odata_payload`

Purpose: flatten the Dataverse OData response shape into row-like records.

Injected parameters:
- `payload_pages`
- `entity_spec`

#### `write_json_snapshot`

Purpose: write the flattened payload to a raw JSON snapshot path.

Injected parameters:
- `json_payload`
- `json_snapshot_path`

### Raw Load

#### `build_snapshot_name`

Purpose: build the raw snapshot filename from `prefix`, `timestamp`, and entity metadata.

Injected parameters:
- `prefix`
- `timestamp`
- `entity_spec`

#### `read_json_snapshot`

Purpose: read the raw JSON snapshot back from disk.

Injected parameters:
- `json_snapshot_path`

#### `build_raw_dataframe`

Purpose: build the raw dataframe from the JSON snapshot content.

Injected parameters:
- `json_snapshot`
- `entity_spec`

#### `add_ingestion_metadata`

Purpose: add metadata columns such as ingestion timestamp, source system, and entity
name.

Injected parameters:
- `raw_df`
- `timestamp`
- `entity_spec`

#### `build_raw_table_path`

Purpose: build the raw delta table path for the current entity.

Injected parameters:
- `raw_path`
- `entity_spec`

#### `write_raw_delta`

Purpose: write the raw dataframe to its raw delta location.

Injected parameters:
- `raw_df`
- `raw_delta_path`

### Enrichment

#### `read_raw_delta`

Purpose: read the raw delta table back for enrichment.

Injected parameters:
- `raw_delta_path`

#### `subset_columns`

Purpose: project the raw dataframe down to the selected columns for enrichment.

Injected parameters:
- `raw_df`
- `entity_spec`

#### `rename_columns`

Purpose: rename columns using the entity's configured rename map.

Injected parameters:
- `raw_df`
- `entity_spec`

#### `apply_type_mapping`

Purpose: cast or normalize columns according to the entity's type map.

Injected parameters:
- `raw_df`
- `entity_spec`

#### `add_business_metadata`

Purpose: add business-facing metadata for the enriched layer.

Injected parameters:
- `enriched_df`
- `entity_spec`

#### `build_enriched_table_path`

Purpose: build the enriched delta table path for the current entity.

Injected parameters:
- `enriched_path`
- `entity_spec`

#### `write_enriched_delta`

Purpose: write the enriched dataframe to disk.

Injected parameters:
- `enriched_df`
- `enriched_delta_path`

### Bookkeeping

#### `record_manifest_entry`

Purpose: record the per-entity outcome for the run manifest.

Injected parameters:
- `entity_spec`
- `json_snapshot_path`
- `raw_delta_path`
- `enriched_delta_path`

---

## Data Contract For The Fixture

### Shape Of One `entity_spec`

Each `entity_spec` should be understood as a single Dataverse-table definition with at
least these logical fields:

- `logical_name`: the Dataverse entity logical name
- `select_columns`: the source columns to request through OData
- `rename_map`: a mapping from source columns to target names
- `type_map`: a mapping from target columns to desired enriched-layer types
- `raw_table_name`: the raw delta table name
- `enriched_table_name`: the enriched delta table name
- `enabled`: optional flag controlling whether the table should be processed

Additional metadata may exist later, but these fields are the stable minimum contract
for this fixture.

### Important Intermediate Bindings

As the fixture evolves, the pipeline should carry these bindings explicitly:

- `entity_spec`: the current table definition from the outer iteration
- `selected_entity`: normalized current entity definition
- `odata_url`: the Dataverse OData URL for the current entity
- `payload_pages`: fetched OData pages
- `json_payload`: flattened extract output
- `json_snapshot_path`: raw JSON snapshot path
- `json_snapshot`: JSON read back from disk
- `raw_df`: the raw dataframe at different points in the raw stage
- `raw_delta_path`: raw delta destination
- `enriched_df`: the dataframe during the enrichment stage
- `enriched_delta_path`: enriched delta destination

### Eventual `result(...)` Outputs

Once terminal primitives exist, this fixture should eventually surface at least:

- the set of processed entity names
- the raw snapshot paths per entity
- the raw delta paths per entity
- the enriched delta paths per entity
- per-entity record or row counts if the final step functions expose them

The exact `result(...)` form is intentionally deferred until terminal primitives are
implemented.

---

## Phase Coverage

| Checkpoint | Phase target | What this fixture adds |
|---|---|---|
| A | Early construction surface (`P1`–`P5`) | nested entity iteration, branching, transforms, fixed kwargs |
| B | Control flow (`N7` + `P6`) | OData pagination with `loop`, `until`, or `repeat` |
| C | Composition and resilience (`N8` + `N9` + `P7` + `P8`) | parallel schema work, retries, wrappers, fault routing |
| D | Observability (`N10` + `P9`) | stage logging and measurement around extract/raw/enrich |
| E | Terminal and runtime support (`N11` + `N12` + `N13` + `P10` + `P11`) | results, return contract, state, context, and full construction-layer shape |
| F | Future runner docs | actual execution semantics for `run(...)`, `validate(...)`, and `describe(...)` |

---

## Phased Pipeline Build-Up

### Checkpoint A — Current Implemented Surface

Available primitives:

```python
let, mutate, each, item, i, when, skip_if, throw, transform, call
```

What becomes expressible now:

- outer entity iteration over the 20 `entity_specs`
- conditional skipping of disabled entities
- transform-based raw and enrichment chains
- fixed kwargs with `call(...)`
- nested `each(...)` inside `transform(...)` for repeated per-column operations

What remains deferred:

- true pagination control flow
- parallel fan-out across entities
- retries or wrappers around API calls
- structured logging and timing
- final `result(...)` outputs and `run(...)`

### Checkpoint B — After Control Flow

Target primitives:

```python
loop, until, repeat
```

What becomes newly expressible:

- page-by-page OData extraction
- repeating requests until no `nextLink` remains
- retry-like repeated attempts where true fault-tolerance primitives are still absent

The most likely insertion point is around `fetch_odata_pages`, which currently stands in
for all page retrieval at once.

### Checkpoint C — After Composition And Fault Tolerance

Target primitives:

```python
parallel, attempt, use
```

What becomes newly expressible:

- processing several entities concurrently
- wrapping API calls with retry or timeout-like handlers
- capturing per-entity failures without collapsing the entire fixture immediately

This is where the fixture can start to resemble a real ingestion orchestration plan.

### Checkpoint D — After Observability

Target primitives:

```python
log, warn, error, measure
```

What becomes newly expressible:

- explicit stage logging for extract, raw, and enrich sections
- timing around slow stages
- inspectable fixture output for `describe(...)` and later runtime diagnostics

### Checkpoint E — After Terminal And Runtime Primitives

Target primitives:

```python
result, return_, Context, run
```

What becomes newly expressible:

- final output contracts
- explicit early returns from subflows where appropriate
- runnable end-to-end examples
- a canonical regression fixture for `run(...)`, `validate(...)`, and `describe(...)`

---

## Current Construction-Layer Pipeline

This section is valid for the full currently implemented construction-layer surface.

It is meant to read like a real pipeline definition a data engineer might actually
author, while still staying construction-first. It uses the public DSL we have now:
iteration, control flow, parallel branches, wrappers, observability, results, and the
runtime support types, but it still does not claim runner semantics.

```python
from pipio import (
    attempt,
    call,
    each,
    item,
    let,
    log,
    loop,
    measure,
    parallel,
    ref,
    result,
    return_,
    skip_if,
    throw,
    transform,
    use,
    warn,
    when,
)
from pipio.behaviors import throttle, timeout, trace
from pipio.errors import NotFoundError, NonRecoverableError, PipelineError

pipeline = [
    let(entity_specs=get_entity_specs),
    measure("dataverse-landing", [
        log("Starting Dataverse landing"),

        each("entity_specs", [
            let(entity_spec=item()),
            let(selected_entity=select_entity),

            skip_if(ref("entity_spec").enabled == False, [
                warn("Skipping disabled entity {entity_spec.logical_name}"),
                let(_=record_skipped_entity),
                return_(),
            ]),

            let(_=validate_entity_config),

            parallel(
                [let(entity_schema=fetch_entity_schema)],
                [let(picklist_schema=fetch_picklist_schema)],
            ),

            measure("extract", [
                let(odata_url=build_odata_url),
                let(json_snapshot_path=build_snapshot_name),

                attempt(
                    use(
                        [timeout(60), throttle(4.0), trace("dataverse-extract")],
                        [
                            let(payload_pages=initialize_payload_pages),
                            let(has_more=check_for_more_pages),
                            loop("has_more", [
                                let(page=fetch_next_page),
                                let(payload_pages=append_page),
                                let(has_more=check_for_more_pages),
                            ]),
                        ],
                    ),
                    otherwise=when(
                        (NotFoundError, [
                            warn("Falling back to cached snapshot for {entity_spec.logical_name}"),
                            let(payload_pages=load_cached_snapshot),
                        ]),
                        (NonRecoverableError, [
                            throw(PipelineError("Dataverse extract failed for {entity_spec.logical_name}")),
                        ]),
                    ),
                ),

                let(json_payload=transform(
                    "payload_pages",
                    flatten_odata_payload,
                    call(write_json_snapshot, json_snapshot_path=ref("json_snapshot_path")),
                )),
            ]),

            measure("raw", [
                let(raw_delta_path=build_raw_table_path),
                let(raw_df=transform(
                    call(read_json_snapshot, json_snapshot_path=ref("json_snapshot_path")),
                    build_raw_dataframe,
                    add_ingestion_metadata,
                    call(write_raw_delta, raw_delta_path=ref("raw_delta_path")),
                )),
            ]),

            measure("enrich", [
                let(enriched_delta_path=build_enriched_table_path),
                let(enriched_df=transform(
                    call(read_raw_delta, raw_delta_path=ref("raw_delta_path")),
                    subset_columns,
                    rename_columns,
                    each(ref("entity_spec").select_columns, [
                        call(
                            apply_type_mapping,
                            column_name=item(),
                        ),
                    ]),
                    add_business_metadata,
                    call(
                        write_enriched_delta,
                        enriched_delta_path=ref("enriched_delta_path"),
                    ),
                )),
            ]),

            let(_=record_manifest_entry),
            result("entity_name", ref("entity_spec").logical_name),
            result("json_snapshot_path", ref("json_snapshot_path")),
            result("raw_delta_path", ref("raw_delta_path")),
            result("enriched_delta_path", ref("enriched_delta_path")),
        ]),
    ]),
]
```

### Notes On The Current Construction-Layer Pipeline

- The outer `each("entity_specs", [...])` is the primary scope boundary.
- `let(entity_spec=item())` makes the current entity explicit as a named binding.
- `skip_if(..., [warn(...), let(...), return_()])` is the cleanest currently available
  construction-layer way to model a disabled-entity fast path.
- `parallel(...)` is used for schema and picklist metadata fan-out, which is a
  believable real-world use of branch-local concurrent work.
- `attempt(...)` and `use(...)` sit around the extract loop where they add the most
  value without making the pipeline feel framework-shaped.
- `measure(...)` is wrapped around the top-level landing flow and the extract/raw/enrich
  stages rather than around individual tiny steps.
- `transform(...)` remains the main dataframe authoring tool in the raw and enrich
  stages.
- The nested `each(ref("entity_spec").select_columns, [...])` keeps column-level
  mapping explicit and exercises `item()` inside `call(...)`.
- `result(...)` is intentionally used only for user-facing outputs, not as a general
  scratch namespace.

### Important Limitation Of The Current Construction-Layer Pipeline

The current pipeline is intentionally construction-first, not execution-first.

In particular:

- the AST is real, but execution semantics still depend on separate runner docs
- the exact fallback semantics inside `attempt(...)` are only modeled structurally here
- `result(...)` and `return_()` shapes are present, but their runtime interaction is not
  claimed beyond the public construction contract
- `record_manifest_entry` is still just a hypothetical step function, not a runner-owned
  manifest system

---

## Future Expansion Map

The construction layer is now fully represented in this fixture. Future expansion is
therefore runner-focused rather than AST-focused.

### Control Flow

- execution semantics for `loop(...)`, `until(...)`, `repeat(...)`, and `return_()`
- exact scope exit behavior inside `each(...)`, `when(...)`, and nested blocks

### Parallel

- branch scheduling and join behavior
- state conflict detection and `ParallelStateConflict`
- `Halt` versus `Continue` runtime behavior

### Fault Tolerance

- exception routing inside `attempt(...)`
- behavior activation lifecycle for `use(...)`
- interaction between fault tolerance and logging/summary collection

### Observability

- template resolution in `log(...)`
- elapsed-time collection in `measure(...)`
- `describe(...)` output for nested blocks and wrapped steps

### Terminal And Runtime

- `run(...)`, `validate(...)`, and `describe(...)` examples once runner docs exist
- final `summary` and `results` expectations
- validation-time versus runtime error boundaries

---

## Test Goals For This Fixture

This document is intended to become a spec-backed test source.

### Immediate Use

- the current construction-layer snippet should be reviewable against the fully
  implemented public surface immediately
- no runner-only semantics should be asserted from the snippet
- the snippet should be translatable into construction-layer unit tests as written

### Phase-Aligned Test Feeding

- the current construction-layer pipeline should feed regression-style AST tests
- focused fragments from it should continue feeding primitive and node tests
- future runner docs should define how this same fixture feeds execution tests
- the observability checkpoint should feed `N10` and `P9`
- the terminal and runtime checkpoint should feed `N11`, `N12`, `N13`, `P10`, and `P11`

### End-State Goal

Once all primitives and runtime structures exist, this fixture should become:

- one canonical regression example for the public DSL
- one canonical `describe(...)` fixture
- one canonical `validate(...)` fixture
- one canonical end-to-end `run(...)` fixture

---

## Maintenance Rule

Do not replace this fixture with a new example as the codebase grows.

Instead:

- extend it at the next checkpoint
- keep the function vocabulary stable
- keep the scenario concrete and Dataverse-specific
- keep earlier checkpoint sections intact so audits can compare the fixture against the
  implemented subset at any time
