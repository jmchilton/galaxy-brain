# Polish debrief

Polished on 2026-12-26 at head `cc84804f6e8`, 7 commits on dev `7a37cb6d63d`. The code changed during polishing, so the November review of this branch doesn't cover all of it. The old head is `backup/issue_20900_before_dev_rebase_20261226` (`bcbd2de187c`) on the fork.

## What changed on the branch

- **Rebase.** One conflict; see [rebase_reconciliation.md](rebase_reconciliation.md). It also led to accepting integral floats such as `5.0` for an integer input, as dev now does for saved defaults.
- **Review of the late commits and the rebase.** Five findings, all fixed; see [the review](subagents/rebase_review_debrief.md). The main one was a regression from this branch: the editor marked valid connections invalid after a step mapped over an untyped collection input in a subworkflow.
- **Checklist**, run twice, the second time at the final head; [all items pass](pr_checklist.md). The first run failed `inputs.test.ts` for mirroring the constant it tested, so it was removed. Nothing now tests that a new collection input in the editor starts as `list`. Also changed:
  - type errors show the value that was sent
  - an unknown landing request gets a clear 404 message
  - the number check shares dev's rule for saved defaults
- **Strengthening, one round:**
  - Sending a restriction's label recorded the label, which is not an allowed value. It now records the value, with a test.
  - The test for a non-string replacement parameter also checks that no history is left.
  - Both tables in the description were measured on this branch as well as on dev.
  - Three highlighted sentences were added for likely misreadings, and several claims were narrowed.

`git range-diff` against the old head: the two refactor commits are unchanged, and the other five changed.

## After polishing

John asked for the run form to stay usable for reruns. `1f94349848d` converts recorded and landing request values: [rerun check](rerun_check.md). The checks below are for `cc84804f6e8`.

## Measurements

The dev columns come from a server on `7a37cb6d63d`, the branch columns from one on this branch before the last commit-message rewrite (same code). Scripts: [requests asking for a new history](scripts/test_probe_requests.py), [values passed on to a tool](scripts/test_probe_tools.py), [IWC inputs](scripts/iwc_input_check.py). To run a probe, copy it to `lib/galaxy_test/api/` and set `PROBE_OUT`.

The implementation debrief and earlier notes say bad values fail at scheduling on dev. Mostly they don't: the invocation completes and the tool's job errors, or the job runs.

## Checks at `cc84804f6e8`

- Unit (`test/unit/workflows`, landing manager, `dataset_collections`): 531 passed, 2 skipped.
- API, 220 of the 650 tests in `test_landing.py` and `test_workflows.py`, chosen by keyword: 219 passed, 1 skipped (WorkflowHub was down).
- Integration, `test_dataset_copy_metadata_files.py` and `test_recalculate_user_disk_usage.py`: 22 passed.
- `make format` changes nothing; ruff, black and isort are clean. mypy from `lib/` on the changed files: one error, in `galaxy/managers/notification.py`, which the branch doesn't touch.
- Client, before the last changes to Python code only: `FormCollectionType` and `FormInputCollection` tests pass.
- **Not run locally on this head:** the other 430 API tests in those files, framework workflow tests, Selenium and Playwright. Fork CI covers them.

**Two failures not explained.** In an earlier API run, `test_invoke_with_unusable_landing_uuid_creates_no_history[unknown]` and `test_run_workflow_from_urls_with_implicit_conversion_on_collection` failed. The run was stopped before it printed why. The machine was out of swap at the time, and the branch was being rebased under that server around the first one. Both passed in the next two runs, on the same code.

## Snapshot

```
created .../differential-review/snapshots/20261226T211654Z-polishing-cc84804f6e8a.json
  polishing @ cc84804f6e8a vs origin/dev (merge-base 7a37cb6d63d3)
  first snapshot: 7 commits, 16 files, 53 hunks
```

It has no "since" summary: the November snapshots aren't on this machine.
