---
pr: 23676
upstream_base_branch: dev
record: galaxy/branches/subworkflow_mapping
---
# Subworkflow mapping: align backend with editor

- [PR #23676](https://github.com/galaxyproject/galaxy/pull/23676) · [branch record](../../../../repositories/galaxy/branches/active/subworkflow_mapping/index.md)

Map every step inside a mapped-over subworkflow over the subworkflow's input shape, as the editor already assumes, instead of only steps the mapped input reaches.

## Children

- `map_over_extraction` — [#23681](https://github.com/galaxyproject/galaxy/pull/23681) · `merged` · `prerequisite` — Extracts `galaxy.workflow.map_over` (`plan_map_over`) ahead of #23676.
- [`mapping_axes_model`](../../../../repositories/galaxy/branches/active/mapping_axes_model/index.md) — `wip` · `stacked` — Map-over as ordered axes plus two `when` fixes, on `collection_matching_typing`. Axis identities moved to #23676 on 2026-12-27.
- [`collection_matching_typing`](../../../../repositories/galaxy/branches/active/collection_matching_typing/index.md) — `wip` · `extracted` — Types `matching.py` and `structure.py` on `dev` and drops their mypy exemptions, without the axes model.
- [`empty_collection_matching_26_2`](../../../../repositories/galaxy/branches/active/empty_collection_matching_26_2/index.md) — `wip` · `prerequisite` — Matching bug fix split from `collection_matching_typing`; targets `release_26.2`.
- [`workflow_test_collection_types_26_2`](../../../../repositories/galaxy/branches/active/workflow_test_collection_types_26_2/index.md) — `wip` · `prerequisite` — Tests declare the collection types they use; ahead of the typing work, targets `release_26.2`.
- [`conditional_subworkflow_map_over_26_2`](../../../../repositories/galaxy/branches/active/conditional_subworkflow_map_over_26_2/index.md) — `wip` · `prerequisite` — `mapping_axes_model`'s two `when` fixes on `release_26.2`.
- [`conditional_subworkflow_nested_list_26_2`](../../../../repositories/galaxy/branches/active/conditional_subworkflow_nested_list_26_2/index.md) — `wip` · `prerequisite` — The nested-list part of `conditional_subworkflow_map_over_26_2` on its own, fixing [#25644](https://github.com/galaxyproject/galaxy/issues/25644); targets `release_26.2`.
- [`unlinked_map_over_identifiers_26_2`](../../../../repositories/galaxy/branches/active/unlinked_map_over_identifiers_26_2/index.md) — `wip` · `related` — Files outputs of linked plus unlinked map-overs under the right identifiers; targets `release_26.2`.
- [`editor_subworkflow_map_over_tests`](../../../../repositories/galaxy/branches/active/editor_subworkflow_map_over_tests/index.md) — `wip` · `extracted` — Editor honors a subworkflow input's declared collection type, plus tests pinning subworkflow map-over; targets `release_26.2`.
- [`mapping_axes_clarity_correctness`](../../../../repositories/galaxy/branches/abandoned/mapping_axes_clarity_correctness/index.md) — `abandoned` · `related` — Typo-created name for `mapping_axes_model`'s review fixes; folded in.
- [`workflow_test_timeouts`](../../../../repositories/galaxy/branches/abandoned/workflow_test_timeouts/index.md) — `abandoned` · `extracted` — `TestJob.timeout` schema field; replaced by a runner-side `SLOW_WORKFLOW_TIMEOUTS` map in #23676.
- [`subworkflow_mapping_per_step_semantics`](../../../../repositories/galaxy/branches/abandoned/subworkflow_mapping_per_step_semantics/index.md) — [#23426](https://github.com/galaxyproject/galaxy/pull/23426) · `abandoned` · `related` — #23369 split half 1, then the RFC that chose callable-boundary semantics.
- [`subworkflow_mapping_when_alignment`](../../../../repositories/galaxy/branches/abandoned/subworkflow_mapping_when_alignment/index.md) — `abandoned` · `related` — `is_aligned_with` guard on the inlining model; superseded, API scenarios ported here.
- mvdbeek's `subworkflow-mapping-26.2` — [#24168](https://github.com/galaxyproject/galaxy/pull/24168) · `closed` · `related` — Reworked #23676 at `6ece27c39d8d` onto `release_26.2` with extra fixes; closed 2026-10-15.
- mvdbeek's `skip-recorded-jobs-of-new-step` — [#25608](https://github.com/galaxyproject/galaxy/pull/25608) · `merged` · `related` — Only the parent schedules a subworkflow, and a subworkflow fails with its parent. On `release_26.0`; reaches `dev` by merge-forward.

## Decisions

- John: "I just don't understand this PR." Making it understandable comes before splitting it; [branch review](../../../../repositories/galaxy/branches/active/subworkflow_mapping/subworkflow_mapping_branch_review.md) is the starting point.
- 2026-11-02: John abandoned `subworkflow_mapping_when_alignment` and `subworkflow_mapping_per_step_semantics` as superseded by this branch. The 2 `when_alignment` API scenarios were ported here with callable-semantics assertions (`16a961062b6`).
- `mapping_axes_model` is not merged (only #23681 is); tracked as this branch's foundation slice.
- The [CWL standing branch](../cwl_fixes_5/index.md) needs inherited mapping for scatter into subworkflows. Keep the generic fix independent. The fork experiment `cwl_fixes_5_subworkflow_mapping` (2026-09-03) adds only two early commits to CWL and remains outside this stack.

- 2026-12-27: rebased onto the rewritten `mapping_axes_model`, new head `833b82695e3` ([debrief](../../../../repositories/galaxy/branches/active/subworkflow_mapping/implementation_debrief.md)). The commits are now cut along the likely split lines.

## Ready to split

As of `833b82695e3`. None has been split off.

- `f8d9a2a25c7`, the editor tests: independent of the rest. Check for overlap with `editor_subworkflow_map_over_tests` first.
- `09c3ff5c8ff`, slow test timeouts: independent, apart from the workflow it names, which `1e1089cdfe9` adds.
- `1e1089cdfe9`, pass-through outputs: a PR of its own on top of `1c1a7d8666d`.
- `8a6fb892d58`, persistence and the migration: last, or not at all. The recovery tests pass without it (9 of 9); pauses and inner lists of different lengths over several rounds are untested.
- `1c1a7d8666d`, the core, isn't smaller yet: about 1,700 added lines with tests. The refinement of axes for inner lists of different lengths is the part to consider deferring.

## Split ideas

From the 2026-11-15 session. The typing and editor-test ideas became branches; John hasn't decided on the rest.

- **Tree algebra**: "refines" and rank are on `structure.py` in `mapping_axes_model` now. Prefix, suffix and same identifiers are still private to the planner.
- **Spike: defer persistence**. Partly done, see above.
- **Spike: defer residual and refinement cases**. First support only inputs exactly covered by inherited axes and independent local inputs; raise "Cannot match" otherwise.
- **Pass-through as a sibling PR**: `shape_passthrough_output` appears to depend on the foundation only.
- **Spec first**: land "Callable workflow boundaries" in `collection_semantics` on its own.
- **Test plumbing**: `SLOW_WORKFLOW_TIMEOUTS`, the populator tweak and `test_invocation_conditional_map_over_inner_collection`.
- **On-branch cleanups**: separate classification from composition, build matches once. The 4-tuple is named (`InheritedInput`) and persisted axis ids are Pydantic models since the rebase.
