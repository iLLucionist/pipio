"""Build and print a Dataverse-flavored demo for the current pipio surface."""

from __future__ import annotations

from pprint import pprint

from pipio import (
    attempt,
    call,
    each,
    error,
    i,
    item,
    let,
    log,
    loop,
    measure,
    mutate,
    parallel,
    ref,
    repeat,
    result,
    return_,
    skip_if,
    state,
    throw,
    transform,
    until,
    use,
    warn,
    when,
)
from pipio.behaviors import throttle, timeout, trace
from pipio.errors import NotFoundError, NonRecoverableError, PipelineError


def get_entity_specs():
    """Return the configured Dataverse entity specs."""
    pass


def select_entity(entity_spec):
    """Normalize the current entity spec."""
    pass


def build_snapshot_name(prefix, timestamp, entity_spec):
    """Build a raw JSON snapshot path."""
    pass


def build_raw_table_path(raw_path, entity_spec):
    """Build the raw delta path for one entity."""
    pass


def build_enriched_table_path(enriched_path, entity_spec):
    """Build the enriched delta path for one entity."""
    pass


def write_enriched_delta(enriched_df, enriched_delta_path):
    """Write the enriched dataframe to delta."""
    pass


def build_odata_url(entity_spec, base_path):
    """Build the OData URL for the current entity."""
    pass


def fetch_entity_schema(entity_spec):
    """Fetch the entity schema needed for downstream mapping."""
    pass


def fetch_picklist_schema(entity_spec):
    """Fetch picklist metadata for code expansion."""
    pass


def initialize_payload_pages():
    """Build the initial payload-page accumulator."""
    pass


def fetch_next_page(odata_url, entity_spec):
    """Fetch the next OData page for the current entity."""
    pass


def append_page(payload_pages, page):
    """Append one page to the payload-page accumulator."""
    pass


def check_for_more_pages(page):
    """Determine whether another OData page remains."""
    pass


def flatten_odata_payload(payload_pages, entity_spec):
    """Flatten the Dataverse OData payload."""
    pass


def write_json_snapshot(json_payload, json_snapshot_path):
    """Write the raw JSON snapshot to disk."""
    pass


def read_json_snapshot(json_snapshot_path):
    """Read the raw JSON snapshot back from disk."""
    pass


def build_raw_dataframe(json_snapshot, entity_spec):
    """Build the raw dataframe from JSON."""
    pass


def add_ingestion_metadata(raw_df, timestamp, entity_spec):
    """Add ingestion metadata to the raw dataframe."""
    pass


def write_raw_delta(raw_df, raw_delta_path):
    """Write the raw dataframe to delta."""
    pass


def read_raw_delta(raw_delta_path):
    """Read the raw delta table back."""
    pass


def subset_columns(raw_df, entity_spec):
    """Subset the raw dataframe to the target columns."""
    pass


def rename_columns(raw_df, entity_spec):
    """Rename columns using the entity spec."""
    pass


def apply_type_mapping(raw_df, column_name, column_position=None, entity_spec=None):
    """Apply the configured target type for one column."""
    pass


def add_business_metadata(enriched_df, entity_spec):
    """Add business-facing metadata to the enriched dataframe."""
    pass


def record_manifest_entry(
    entity_spec,
    json_snapshot_path=None,
    raw_delta_path=None,
    enriched_delta_path=None,
    entity_position=None,
):
    """Record a per-entity manifest entry."""
    pass


def record_skipped_entity(entity_spec):
    """Record that one entity was skipped by configuration."""
    pass


def load_cached_snapshot(entity_spec, json_snapshot_path=None):
    """Load a cached snapshot when the live extract is unavailable."""
    pass


def validate_entity_config(entity_spec):
    """Validate the current entity configuration before extraction."""
    pass


def build_entity_key():
    """Build a normalized entity key for mutation examples."""
    pass


def mark_entity_started():
    """Mark the entity as started for mutation examples."""
    pass


def wait_one_second():
    """Wait once while polling for an external condition."""
    pass


def check_sync_complete():
    """Check whether an external sync completed."""
    pass


def compute_backfill_passes():
    """Compute how many fixed replay passes are needed."""
    pass


def build_extract_stage():
    """Build the extract and snapshot stage."""

    return measure("extract", [
        log("Starting extract for {entity_spec.logical_name}"),
        parallel(
            [let(entity_schema=fetch_entity_schema)],
            [let(picklist_schema=fetch_picklist_schema)],
        ),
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
                (NotFoundError, [warn("Falling back to cached snapshot for {entity_spec.logical_name}")]),
                (NonRecoverableError, [throw(PipelineError("Dataverse extract failed for {entity_spec.logical_name}"))]),
                otherwise=[let(payload_pages=load_cached_snapshot)],
            ),
        ),
        let(json_payload=transform(
            "payload_pages",
            flatten_odata_payload,
            call(write_json_snapshot, json_snapshot_path=ref("json_snapshot_path")),
        )),
    ])


def build_raw_stage():
    """Build the raw dataframe and raw delta stage."""

    return measure("raw", [
        let(raw_delta_path=build_raw_table_path),
        let(raw_df=transform(
            call(
                read_json_snapshot,
                json_snapshot_path=ref("json_snapshot_path"),
            ),
            build_raw_dataframe,
            add_ingestion_metadata,
            call(write_raw_delta, raw_delta_path=ref("raw_delta_path")),
        )),
    ])


def build_enrich_stage():
    """Build the enrichment and enriched delta stage."""

    return measure("enrich", [
        let(enriched_delta_path=build_enriched_table_path),
        let(enriched_df=transform(
            call(read_raw_delta, raw_delta_path=ref("raw_delta_path")),
            subset_columns,
            rename_columns,
            each(ref("entity_spec").select_columns, [
                call(
                    apply_type_mapping,
                    column_name=item(),
                    column_position=i(),
                ),
            ]),
            add_business_metadata,
            call(
                write_enriched_delta,
                enriched_delta_path=ref("enriched_delta_path"),
            ),
        )),
    ])


def build_enabled_entity_flow():
    """Build the happy-path flow for one enabled Dataverse entity."""

    return [
        let(_=validate_entity_config),
        mutate(ref("selected_entity").entity_key, build_entity_key),
        ref("selected_entity").started_at.set(mark_entity_started),
        build_extract_stage(),
        build_raw_stage(),
        build_enrich_stage(),
        let(_=record_manifest_entry),
        result("entity_name", ref("entity_spec").logical_name),
        result("json_snapshot_path", ref("json_snapshot_path")),
        result("raw_delta_path", ref("raw_delta_path")),
        result("enriched_delta_path", ref("enriched_delta_path")),
    ]


def build_dataverse_pipeline():
    """Build the readable Dataverse pipeline for the current surface."""

    return [
        let(entity_specs=get_entity_specs),
        measure("dataverse-landing", [
            log("Starting Dataverse landing for {len(entity_specs)} entities"),
            each("entity_specs", [
                let(entity_spec=item()),
                let(selected_entity=select_entity),
                skip_if(ref("entity_spec").enabled == False, [
                    warn("Skipping disabled entity {entity_spec.logical_name}"),
                    let(_=record_skipped_entity),
                    return_(),
                ]),
                *build_enabled_entity_flow(),
            ]),
        ]),
    ]


def build_surface_examples():
    """Build smaller standalone nodes for the implemented surface."""

    return {
        "binding_ref": ref("entity_spec").logical_name,
        "state_ref": state("manifest_entries")[0],
        "combined_predicate": (ref("entity_spec").enabled == True)
        & (state("retry_count") < 3),
        "or_predicate": (state("mode") == "full") | (state("mode") == "delta"),
        "mutate_node": mutate(ref("selected_entity").entity_key, build_entity_key),
        "ref_set_node": ref("selected_entity")["status"].set(mark_entity_started),
        "skip_node": skip_if(state("retry_count") > 5, throw(RuntimeError("too many retries"))),
        "branch_node": when(
            (ref("entity_spec").enabled == False, [throw(ValueError("disabled entity"))]),
            (state("retry_count") > 5, [throw(RuntimeError("retry ceiling reached"))]),
            otherwise=[call(record_manifest_entry, entity_position=7)],
        ),
        "loop_node": loop("has_more", [
            let(page=fetch_next_page),
            let(payload_pages=append_page),
            let(has_more=check_for_more_pages),
        ]),
        "until_node": until("sync_complete", [
            let(_=wait_one_second),
            let(sync_complete=check_sync_complete),
        ]),
        "repeat_node": repeat(compute_backfill_passes, [
            let(_=record_manifest_entry),
        ]),
        "transform_node": transform(
            "raw_df",
            subset_columns,
            call(apply_type_mapping, column_name="statecode"),
        ),
        "parallel_node": parallel(
            [let(entity_schema=fetch_entity_schema)],
            [let(picklist_schema=fetch_picklist_schema)],
        ),
        "attempt_node": attempt(
            use(timeout(30), let(payload_pages=initialize_payload_pages)),
            otherwise=when(
                (NotFoundError, [warn("Snapshot missing for {entity_spec.logical_name}")]),
                otherwise=[throw(PipelineError("Unable to initialize payload pages"))],
            ),
        ),
        "measure_node": measure("write", [
            log("Writing enriched output for {entity_spec.logical_name}"),
            let(_=write_enriched_delta),
        ]),
        "result_node": result({"snapshot": "json_snapshot_path", "raw": "raw_delta_path"}),
        "return_node": return_("enriched_df", "raw_delta_path"),
    }


def main() -> None:
    """Build the demo AST and print it for manual inspection."""

    pipeline = build_dataverse_pipeline()
    examples = build_surface_examples()

    print("Dataverse pipeline")
    pprint(pipeline)
    print()

    print("Current-surface examples")
    pprint(examples)


if __name__ == "__main__":
    main()
