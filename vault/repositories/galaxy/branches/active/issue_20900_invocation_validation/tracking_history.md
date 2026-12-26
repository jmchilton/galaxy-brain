# Tracking history

Imported from the branch agent on 2026-10-09; this preserves the recorded decisions and evidence. CI has not been refreshed by this migration.

- Branch `issue_20900_invocation_validation` (`9b18c329c8f`, off dev) — Description: Rejects bad workflow invocation requests at the API before side effects: parameter types/restrictions, data/collection type, deleted/missing inputs (404 not 500), disconnected required subworkflow inputs, scheduler/object store/on_complete/landing, non-workflow-compatible tools; validation now runs before history creation; `no_add_to_history: false` fixed; refs #20900; blockers: fork CI on `9b18c329c8f` has relevant API reds — valid requests now get 400/500 (`test_subcollection_mapping`, `test_extract_workflows_with_dataset_collections`, `test_mapping_and_subcollection_mapping`, `test_workflow_resume_with_mapped_over_collection_input`, `test_run_replace_params_over_default`, `test_workflow_rerun_with_use_cached_job_hides_output`, …), Workflow framework also red; packages red is social-auth (unrelated); E2E still queued. [Implementation debrief](implementation_debrief.md). [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:issue_20900_invocation_validation?expand=1).

## Rebase reconciliation — 2026-10-15

John requested incorporation of the four polished fixes. Published `07377e10531`; extraction branches unchanged. Focused review passed; 72 API cases passed, four previously recorded mapping/cached-rerun/replacement cases still fail. Full branch remains blocked; recorded four further split candidates and moved to `branches_need_decision`. Current implementation debrief holds validation evidence.

## Further extraction handoff — 2026-10-15

All four further candidates implemented independently on release_26.2 at `0c70fdd5182`, pushed and queued for CI. See current index and standalone branch records for reviews/tests. Source main code unchanged at `07377e10531`; prior rebase handoff and unresolved main-branch validation failures remain applicable.

## Bug-fix extractions — 2026-10-14

John requested four independent dev-based fixes before the larger validation branch. The original implementation branch remains intact.

- [Honor no_add_to_history false](../../abandoned/invocation_no_add_to_history_false/index.md): pushed as `invocation_no_add_to_history_false`; reviewed and 3 API regressions passed.

- [Expected parameter failures](../../merged/invocation_parameter_expected_failure/index.md): pushed as `invocation_parameter_expected_failure`; reviewed and 194 workflow unit tests passed (1 skipped).

- [Missing invocation input 404s](../../merged/invocation_missing_input_404/index.md): pushed as `invocation_missing_input_404`; reviewed, four missing-input cases and a valid collection invocation passed.

- [Unknown scheduler rejection](../../merged/invocation_unknown_scheduler/index.md): pushed as `invocation_unknown_scheduler`; reviewed and 3 API cases passed.

All four branches start independently at dev `c63ffc2ccae`, are pushed to the fork, and are handed off under `branches_implemented_needs_ci`. The source branch was not rewritten; eventual reconciliation can drop the extracted patches once upstream contains them. These extractions do not resolve the broader branch's recorded validation regressions or conflicts.

## Polished-fix reconciliation — 2026-10-15

Published `07377e10531` on current dev `88127f42979`, incorporating all nine polished commits before replaying the larger validation work. Four polished branches unchanged. Original head preserved at `backup/issue_20900_before_polished_rebase_20261015`. Independent review passed. API: 72 passed, 4 inherited failures (mapping, cached rerun, replacement parameters); workflow/doctests: 209 distinct passed, 1 skipped; landing units: 8 passed; generator: 3 passed. Main change remains blocked for upstreaming. No further extraction or PR created.

## Four further release 26.2 extractions — 2026-10-15

John requested all four remaining candidates as standalone branches. Each starts directly at `release_26.2` commit `0c70fdd5182`, has one independent commit, is pushed and reviewed, and is queued under `branches_implemented_needs_ci`. Source branch remains `07377e10531`; its recorded blockers are unchanged.

- [invocation_object_store_validation](../../merged/invocation_object_store_validation/index.md) — Validate workflow object-store preferences.
- [invocation_completion_action_validation](../../merged/invocation_completion_action_validation/index.md) — Reject unknown completion actions.
- [invocation_tool_compatibility](../../merged/invocation_tool_compatibility/index.md) — Reject incompatible workflow tools early.
- [invocation_subworkflow_input_connections](../../merged/invocation_subworkflow_input_connections/index.md) — Reject disconnected required subworkflow inputs.

Combined focused local runs: 216 passed, 2 skipped. All applicable hooks and branch-specific review processes passed. Fresh fork CI has not been assessed; no PRs created.
