# Responses to mvdbeek's review of 2026-11-23 (posted 2026-12-17)

Fixes are at `2362eab2486`: rebase onto dev `c6adbd1fde1`, then `ebaedb43867` and `2362eab2486` on top.

## Top-level review

Thanks Marius. Rebased onto current `dev` and addressed everything:

- **Migration parent.** `dev` has moved again since your review: `ee1d1a3bdc65` (completion watch table) now sits on `b9467a8c12de`, so `down_revision` is `ee1d1a3bdc65`. The rebased tree has a single head, `6f9a3b2c1d80`.
- **`latest_rerun_invocation_id`.** Dropped, with its successor query. The column, the payload field, `is_rerun` and `rerun_of_invocation_id` stay. The reverse link and its semantics (deleted histories, direct vs transitive) move to the display PR. Description updated.
- The smaller points are answered inline. CI on the new head will be the first run of `test_workflow_rerun_records_source`.

## Inline: migration `down_revision`

Done. It's `ee1d1a3bdc65` rather than `b9467a8c12de`, because `dev` gained the completion watch migration after your review.

## Inline: second copy of `security_check`

Moved to `WorkflowsManager.accessible_invocation_ids`, next to `check_security`. `check_security`'s docstring names it, and its docstring says to keep it in step with `security_check`. With `latest_rerun_invocation_id` gone there's only the one query left.

`test_workflow_invocation_rerun_access` now also covers the admin branch (admin sees the source after the history is made private) and the share branch (share the source history with the second user and they get `rerun_of_invocation_id` back). It fails with the share clause removed.

## Inline: no `History.deleted` filter

Moot now that `latest_rerun_invocation_id` is out. I've noted it as an open question for the display PR.

## Inline: nested source via `top_level_stored_workflow`

Switched to `rerun_of_invocation.workflow.stored_workflow_id != stored_workflow.id`, and added `test_workflow_invocation_rerun_rejects_subworkflow_source`.

The test passes on the old check too, though. A subworkflow built from a raw description gets its own hidden `StoredWorkflow` (`build_workflow_from_raw_description(..., hidden=True)`), so `top_level_stored_workflow` returned that one rather than walking up to the parent's. The parent walk only applies to `Workflow` rows with no stored workflow. The new check still drops the walk and rules that case out.

## Inline: `DecodedDatabaseIdField` nit

Done. The service no longer decodes the id itself. A malformed id is still a 400 (`test_workflow_invocation_rerun_invalid_source`), and `schema.ts` is unchanged for this field.
