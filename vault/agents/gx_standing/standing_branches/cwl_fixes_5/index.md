---
upstream_base_branch: dev
record: galaxy/branches/cwl_fixes_5
---
# CWL tool and workflow conformance

- No PR yet · [branch record](../../../../repositories/galaxy/branches/active/cwl_fixes_5/index.md) · [CWL project](../../../../projects/cwl/index.md) · [workflow feature plans](../../../../projects/cwl/workflow_features/INDEX.md)

Make CWL workflows run correctly in Galaxy. Start by measuring the existing branch and reconciling CWL scatter with Galaxy's subworkflow mapping. Use the resulting behavior to decide where to split the work.

## Children

- [`subworkflow_mapping`](../../../../repositories/galaxy/branches/active/subworkflow_mapping/index.md) — [#23676](https://github.com/galaxyproject/galaxy/pull/23676) · `draft` · `prerequisite` — Its [standing branch](../subworkflow_mapping/index.md) owns inherited mapping, conditions and recovery. Only the CWL subworkflow scatter rewrite waits on that behavior.
- [`cwl_scatter_inputs`](../../../../repositories/galaxy/branches/abandoned/cwl_scatter_inputs/index.md) — `abandoned` · `extracted` — Changed parsed flags without a runtime consumer on the target base.
- [`cwl_output_collection_polling`](../../../../repositories/galaxy/branches/abandoned/cwl_output_collection_polling/index.md) — `abandoned` · `extracted` — Reduced waits in the test harness without demonstrating a conformance gain.

## Decisions

- Keep `dev` as the base. Neither standing tip contains the other. The fork experiment `cwl_fixes_5_subworkflow_mapping` (`d04a1b7c2cc`) adds only the callable-boundary tests and an early axes model to CWL. It lacks propagation and recovery. Keep it for comparison.
- 2026-12-27 — John abandoned both extractions as too insubstantial for standalone PRs. Defer new child proposals until the [original split decision](../../../../repositories/galaxy/branches/active/cwl_fixes_5/tracking_history.md) is satisfied. Keep inline ID resolution, scatter flags and any necessary test harness changes with the workflow behavior they support.
- On 2026-12-26 the CWL tip `96af0310d25` had 230 commits beyond merge base `027bd4b0831`. A merge preview against `dev` `7a37cb6d63d` reported 84 conflicting paths, 34 under CI workflows. Omit the temporary workflow deletions in `e1a15d2b2dc` from any replay.

## Replacing the CWL mapping code

1. Before replay, finish the [v1.2 scatter baseline](scatter_baseline.md) on `96af0310d25` with the same fixtures. Start with `simple-simple-scatter.cwl` from the [ten nested workflows](../../../../projects/cwl/SUBWORKFLOW_MAPPING_EXTRACTION_PLAN.md). Follow the inputs through import, persistence and execution and compare the actual output with the fixture. Run one suite at a time.
2. Once the generic behavior is available on `dev` or a pinned mapping tip, try a separate integration branch there. Reconcile `f5d5a0c9565`, `088f9b5637b` and `e5d3a250ba0` against inherited axes. Replace `_iter_parent_mapping_x_scatter` and `_build_combined_collection_info` first. Keep synthetic flat products until flat order and output shape pass separately.
3. Compare the same CWL cases and the generic 2 × 3 example. Expect two outer jobs and six distinct inner jobs with a `list:list` output. Check outer `when` and scheduler recovery. Only change the standing relationship to `stacked` and pair the repository parent/child fields if CWL actually takes the unmerged mapping branch as its base.
