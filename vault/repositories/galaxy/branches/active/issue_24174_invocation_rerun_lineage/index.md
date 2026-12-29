---
upstream_base_branch: dev
pr: 24786
---

# Invocation rerun lineage (#24174)

- [PR #24786](https://github.com/galaxyproject/galaxy/pull/24786)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_24174_invocation_rerun_lineage)

## Status

Backend-only (`attention`): `9b43d056a24` drops `is_rerun` and documents the payload field, pushed 2026-12-22; [PR description](pr_description.md) synced to GitHub (Human Review section kept from the live body, which lists post-review commits).

PR [#24786](https://github.com/galaxyproject/galaxy/pull/24786) approved by mvdbeek 2026-12-18 (approval still standing on `9b43d056a24`); John replied to his motivation question 2026-12-22; PR body updated and both schema nits answered 2026-12-22; John answered mvdbeek's 2026-12-23 objection on 2026-12-29 and won't merge it; to be closed on or after 2027-01-05.

CI on `9b43d056a24`: two unrelated reds, failed jobs rerun 2026-12-23 (API `test_referenced_output_seeds_collection_producing_tool` metadata race, "Failed to find HDA with id"; packages `test_export_simple_invocation_to_ro_crate` validator network drop). Green otherwise; green on `57be5b4f594`.

## Decisions

- Issue: https://github.com/galaxyproject/galaxy/issues/24174. Targets dev: it adds a database migration.
- Direct-lineage MVP: an indexed nullable self foreign key (`rerun_of_invocation_id`), source access validation, access-filtered source/latest direct-rerun links, both run forms, a card badge, and links in the grid's expanded row. Request exports remain independent; model-store imports discard lineage. No transitive grouping, edited-step metadata, or import remapping ([scope evaluation](scope_evaluation.md)).
- 2026-11-04: John chose to rebase, run the missing hardening steps (baseline refactor, performance challenge, Codex review, check branch), then polish.
- 2026-11-04: John decided a rerun's source must be an invocation of the same stored workflow (any version); a different workflow, including an identical copy, is rejected with 400 (`9a8bf84c5ab`). John asked for a PR description without hedging.
- 2026-11-06: John decided the grid has no rerun hint on collapsed rows; lineage moves to a compact line in the expanded row, and full-page views keep their banners (`d66dcdb412b`).
- 2026-11-07: John dropped `test_invocations_lineage.py` and `test_invocation_rerun_migration.py` in differential review (`683e2f05365`).
- 2026-11-21: after mvdbeek and ahmedhamidawan found the display too prominent, John had all client display (banners, card badge, grid line, their vitests, lineage E2E and selectors) stripped; run forms still submit `rerun_of_invocation_id`, and `schema.ts` stays. History rewritten via filter-branch (backend byte-identical to `683e2f05365`; backup `issue_24174_pre_ui_strip_backup_683e2f05365`); new E2E `test_workflow_rerun_records_source` checks run-form submission via the API (red with the simple-form submit removed). Display left for a follow-up with the #22590 list rework.
- 2026-12-17: per mvdbeek's review, dropped `latest_rerun_invocation_id` (reverse link and its deleted-history semantics go to the display PR), moved the SQL access rule to `WorkflowsManager.accessible_invocation_ids`, compared sources by `stored_workflow_id`, and typed the payload field `DecodedDatabaseIdField`.
- 2026-12-22: per mvdbeek's "redundant" nit, John dropped `is_rerun` (no consumer; a list-view flag ships with the display PR) and the payload field's description now says what it does, who sets it and why (`9b43d056a24`).
- 2026-12-29: John won't merge this in the abstract despite the approval; leave the PR open a week, then close it. The branch is kept until a feature that needs rerun lineage picks it up. Don't merge.
- Worktree: `~/projects/worktrees/galaxy/branch/issue_24174_invocation_rerun_lineage`.

## Notes

[Implementation and handoff](implementation_debrief.md) · [Plan](plan.md) · [Initial implementation](initial_implementation_debrief.md) · [Testing environment](testing_environment.md)

[Backend review](subagents/backend_review.md) · [Backend implementation](subagents/backend_implementation.md) · [Client review](subagents/client_review.md) · [Client implementation](subagents/client_implementation.md) · [Helper revision review](subagents/helper_revision_review.md)

[Test challenges](test_challenges_debrief.md) · [E2E polish](polish_e2e_tests_debrief.md) · [Strict review](thermo_nuclear_review.md) · [Scope evaluation](scope_evaluation.md) · [Screenshot index](screenshot_debrief.md)

[Performance challenges](performance_challenges_debrief.md) · [Codex review](codex_review.md) · [Baseline refactor](baseline_refactor.md)

## History

- 2026-10-16: fixed five branch-specific CI typing errors (migration return annotations, Alembic context import, SQLAlchemy result views in the migration regression); behavior unchanged.
- 2026-11-04: rebased onto dev (one conflict in `services/workflows.py`, resolved by keeping dev's scheduler/tool/on-complete checks before resolving the rerun source). The Alembic chain stayed linear (`64d49ad328d4` is still dev's head), so the migration needed no re-parenting. Migration round-trip, model-store lineage, both lineage API tests and 143 related client tests pass locally.
- 2026-11-04 hardening gaps: performance challenge batched lineage resolution into two queries per serialization batch, with the history access rule in SQL (611 → 10 statements for a heavily rerun published invocation). Codex review found no defects. Baseline refactor split out a leading no-behavior-change commit (`9bf74e3ee40`, batch serialization path). Check branch: `make format` clean; mypy run as CI does (from `lib/`) flagged 9 branch typing errors in the new unit test and lineage code, fixed in `830d058c5be`.
- 2026-11-04 polish: regenerated screenshots, checklist (all pass), PR description, titles and tags. Strengthening added a differential test of the SQL access clause against `check_security` and split 400/404 invalid-source API tests (`9df72d8d97a`).
- 2026-11-04 revision: same-workflow rule for rerun sources, with `test_workflow_invocation_rerun_same_workflow` (copy rejected, newer version accepted); access test now reruns the published original workflow. Description de-hedged.
- 2026-11-04 revision: at John's request, the invocations grid's "Run type" text column became a header-less icon column before the workflow name (muted rerun icon with tooltip and screen-reader text, reruns only), via a new generic `icon` grid cell type (`cfe3e41cbd2`, E2E fix `a6e2ed29d04`). GridList vitest, vue-tsc and the lineage E2E pass; grid screenshot recaptured.
- 2026-11-06 revision: dropped those two commits and replaced the "Run type" column with a compact lineage line in the expanded row, via a `compact` prop on `WorkflowInvocationLineage` (`d66dcdb412b`). Grid and invocation state vitest (71), vue-tsc and the lineage E2E pass; grid screenshot retaken. Force-pushed. The worktree was on pre-rebase history, so it moved to the pushed line and the old commits stay on local branch `issue_24174_pre_rebase_backup_fd978a7980b`.
- 2026-12-17: rebased onto dev `c6adbd1fde1` (backup `issue_24174_pre_review2_backup_d0cfbada671`); kept both sides in the model, `run_request.py`, run-form and test-constant conflicts; migration re-parented to `ee1d1a3bdc65` (single head). Review fixes `ebaedb43867` (manager move, latest link dropped, share/admin access test, red without share clause) and `2362eab2486` (stored-workflow-id check with subworkflow test, which was already green since API-built subworkflows get a hidden `StoredWorkflow`; `DecodedDatabaseIdField`). Force-pushed.
- 2026-12-17: CI on `2362eab2486` caught `test_workflow_invocation_rerun_lineage` replaying an `instance=True` exported request against the stored workflow id; passed locally only because the ids coincided. Fixed in `57be5b4f594` with a workflow-id assertion (red without the fix after `test_workflow_invocation_rerun_same_workflow` shifts ids).
