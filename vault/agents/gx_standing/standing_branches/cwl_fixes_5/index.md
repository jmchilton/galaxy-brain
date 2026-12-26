---
upstream_base_branch: dev
record: galaxy/branches/cwl_fixes_5
---
# CWL tool and workflow conformance

- No PR yet · [branch record](../../../../repositories/galaxy/branches/active/cwl_fixes_5/index.md) · [CWL project](../../../../projects/cwl/index.md) · [workflow feature plans](../../../../projects/cwl/workflow_features/INDEX.md)

Use the working examples on `cwl_fixes_5` to land independently testable CWL changes on `dev`. Let Galaxy own mapping across subworkflow boundaries and CWL own which inputs scatter, their order and the requested output shape.

## Children

- [`subworkflow_mapping`](../../../../repositories/galaxy/branches/active/subworkflow_mapping/index.md) — [#23676](https://github.com/galaxyproject/galaxy/pull/23676) · `draft` · `prerequisite` — Its [standing branch](../subworkflow_mapping/index.md) owns inherited mapping, conditions and recovery. Only the CWL subworkflow scatter rewrite waits on that behavior.
- [`cwl_scatter_inputs`](../../../../repositories/galaxy/branches/active/cwl_scatter_inputs/index.md) — `wip` · `extracted` — Apply `scatterMethod` only to inputs listed in `scatter` so another input can use the full array for `valueFrom`.
- [`cwl_output_collection_polling`](../../../../repositories/galaxy/branches/active/cwl_output_collection_polling/index.md) — `wip` · `extracted` — Skip whole-history waits while reading completed CWL outputs, including extra files.
- `cwl_inline_subworkflow_ids` — `proposed` · `extracted` — Resolve inputs of inline subworkflows whose CWL ID is a blank node. All ten [nested scatter fixtures](scatter_baseline.md) fail during import on `dev`, before scheduling.

## Decisions

- Keep `dev` as the base. Neither standing tip contains the other. The fork experiment `cwl_fixes_5_subworkflow_mapping` (`d04a1b7c2cc`) adds only the callable-boundary tests and an early axes model to CWL. It lacks propagation and recovery. Keep it for comparison.
- John asked to start the independent extractions on 2026-12-26. Keep the [remaining PR split](../../../../repositories/galaxy/branches/active/cwl_fixes_5/tracking_history.md) open until replay and conformance.
- On 2026-12-26 the CWL tip `96af0310d25` had 230 commits beyond merge base `027bd4b0831`. A merge preview against `dev` `7a37cb6d63d` reported 84 conflicting paths, 34 under CI workflows. Omit the temporary workflow deletions in `e1a15d2b2dc` from any replay.

## First extractions

- [Scatter inputs](../../../../repositories/galaxy/branches/active/cwl_scatter_inputs/implementation_debrief.md) takes the parser change from `5c411467083` ([GAP3](../../../../projects/cwl/workflow_features/PLAN_GAP3_DOTPRODUCT_VALUEFROM.md)). Recheck `wf_scatter_twoparam_dotproduct_valuefrom` per version before changing `RED_TESTS`.
- [Output polling](../../../../repositories/galaxy/branches/active/cwl_output_collection_polling/implementation_debrief.md) takes the wait changes from `27b501893af`, extends them to extra files and retains dataset details for original filenames. Drop the blanket metadata reuse during replay.

## Replacing the CWL mapping code

1. Before replay, finish the [v1.2 scatter baseline](scatter_baseline.md) on `96af0310d25` with the same fixtures. The [extraction plan](../../../../projects/cwl/SUBWORKFLOW_MAPPING_EXTRACTION_PLAN.md) identifies ten scatter workflows.
2. Once the generic behavior is available on `dev` or a pinned mapping tip, try a separate integration branch there. Reconcile `f5d5a0c9565`, `088f9b5637b` and `e5d3a250ba0` against inherited axes. Replace `_iter_parent_mapping_x_scatter` and `_build_combined_collection_info` first. Keep synthetic flat products until flat order and output shape pass separately.
3. Compare the same CWL cases and the generic 2 × 3 example. Expect two outer jobs and six distinct inner jobs with a `list:list` output. Check outer `when` and scheduler recovery. Only change the standing relationship to `stacked` and pair the repository parent/child fields if CWL actually takes the unmerged mapping branch as its base.
