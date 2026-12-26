---
upstream_base_branch: dev
record: galaxy/branches/cwl_fixes_5
---
# CWL tool and workflow conformance

- No PR yet · [branch record](../../../../repositories/galaxy/branches/active/cwl_fixes_5/index.md) · [CWL project](../../../../projects/cwl/index.md) · [workflow feature plans](../../../../projects/cwl/workflow_features/INDEX.md)

Use the working examples on `cwl_fixes_5` to land independently testable CWL changes on `dev`. Let Galaxy own mapping across subworkflow boundaries and CWL own which inputs scatter, their order and the requested output shape.

## Children

- [`subworkflow_mapping`](../../../../repositories/galaxy/branches/active/subworkflow_mapping/index.md) — [#23676](https://github.com/galaxyproject/galaxy/pull/23676) · `draft` · `prerequisite` — Its [standing branch](../subworkflow_mapping/index.md) owns inherited mapping, conditions and recovery. Only the CWL subworkflow scatter rewrite waits on that behavior.
- `cwl_scatter_inputs` — `proposed` · `extracted` — Apply `scatterMethod` only to inputs listed in `scatter`. A parser test can check the import flags without running a subworkflow.

## Decisions

- Keep `dev` as the base. Neither standing tip contains the other. The fork experiment `cwl_fixes_5_subworkflow_mapping` (`d04a1b7c2cc`) adds only the callable-boundary tests and an early axes model to CWL. It lacks propagation and recovery. Keep it for comparison.
- Preserve the [branch decision](../../../../repositories/galaxy/branches/active/cwl_fixes_5/tracking_history.md) to settle the PR split after replay and conformance. The child above is a proposal. No umbrella PR or restack has been agreed.
- On 2026-12-26 the CWL tip `96af0310d25` had 230 commits beyond merge base `027bd4b0831`. A merge preview against `dev` `7a37cb6d63d` reported 84 conflicting paths, 34 under CI workflows. Omit the temporary workflow deletions in `e1a15d2b2dc` from any replay.

## First extraction to try

Use the parser and unit test from `5c411467083` ([GAP3](../../../../projects/cwl/workflow_features/PLAN_GAP3_DOTPRODUCT_VALUEFROM.md)). Both hunks apply to the above `dev`. Check that `echo_in1` and `echo_in2` scatter by dot product while `first` stays disabled and retains `value_from`. The generator hunk no longer applies. Remove `wf_scatter_twoparam_dotproduct_valuefrom` from each version's `RED_TESTS` only after it passes there (v1.0, v1.1, v1.2).

Another independent candidate is `27b501893af`. Measure history polls while comparing a large collection output and check that reusing element metadata still produces the same CWL result.

## Replacing the CWL mapping code

1. Before replay, measure v1.2 scatter on `96af0310d25`. Save the fixture revision and per-test outcomes, including conditional and nested cases. The [extraction plan](../../../../projects/cwl/SUBWORKFLOW_MAPPING_EXTRACTION_PLAN.md) identifies ten scatter workflows. The generator downloads moving fixtures, so compare the same inputs on both sides.
2. Once the generic behavior is available on `dev` or a pinned mapping tip, try a separate integration branch there. Reconcile `f5d5a0c9565`, `088f9b5637b` and `e5d3a250ba0` against inherited axes. Replace `_iter_parent_mapping_x_scatter` and `_build_combined_collection_info` first. Keep synthetic flat products until flat order and output shape pass separately.
3. Compare the same CWL cases and the generic 2 × 3 example. Expect two outer jobs and six distinct inner jobs with a `list:list` output. Check outer `when` and scheduler recovery. Only change the standing relationship to `stacked` and pair the repository parent/child fields if CWL actually takes the unmerged mapping branch as its base.
