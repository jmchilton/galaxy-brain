# Initial implementation debrief

Four commits on `961cb7cc937` (`selenium_standalone_package`), pushed to the fork at `cbc4f1de7ed`. Each of the four tests passes locally under Playwright.

## What was extracted

| Source on `galaxy_ui_driver` | Here | Test |
|---|---|---|
| `71d96808647` | `b59fbb3f8a2` | `test_user_activation.py::test_inactive_user_cannot_upload` |
| `9b5694fb8f2` | `e00f24bb1c6` | `test_upload_activity.py::test_paste_content_spaces_to_tabs` |
| `597fe3f56d8` | `acebedef47b` | `test_uploads.py::test_upload_files_from_one_selection` |
| `67f93344085` | `cbc4f1de7ed` | `test_history_archive.py::test_archive_current_history` |

The cherry-picks applied without conflicts.

## Changed from the standing branch

- **Left out as gxui-only:** `preferences.cards`, `preferences.card`, and the collection panel's `element_title` and `element_peek`, which rode along in `71d96808647`. No test uses them.
- **`UsesUploadActivity` mixin dropped** from `TestUserActivationSeleniumIntegration`; the base gives every context the upload helpers.
- **`progress_row_error` → `progress_error`**, `.upload-progress-view .error-message`, without the `nth-child` row index.
- **Spaces→Tabs checkbox by test id.** `UploadTableOptionsCell.vue` maps all four option keys to a `data-test-id` (`space-to-tab-toggle` and `to-posix-lines-toggle` are new) instead of matching the checkbox's `title`, which `v-g-tooltip` blanks on hover.
- **`_apply_metadata`** is shared by `_create_item` and `stage_paste_links`, so pasted links take `space_to_tab` as well.
- **`stage_local_files(test_paths)`** returns the staged items and has no `metadata_list`. The test uses the base's `start_and_wait_for_uploaded_hids`.
- **Archive test checks the card by history id**: absent under My Histories, then present with its name under Archived Histories. `navigate_to_archived_histories` waits for the tab to be active instead of a raw `wait_for_selector`.

Details of the review are in [the implementation review](subagents/implementation_review.md).

## Test results

Playwright, headless, one process at a time:

- The three framework tests: 3 passed on the final tree.
- `test_inactive_user_cannot_upload`: passed, on its own Galaxy (:8190) behind a Vite (:5280), before the review fixes. Those fixes don't touch what it uses, apart from `_create_item`.
- `test_uploads.py::test_upload_deferred`, which goes through `stage_paste_links`: passed with `_apply_metadata`.
- `UploadTableOptionsCell.test.ts`: 1 passed.

`ruff`, `black --check` and `isort --check` pass on the changed Python files; `prettier --check` and `eslint` pass on the two client files. `mypy` on `upload_activity_helpers.py` reports two fewer messages than the base.

The host ran at a load average of 20 to 40 from other sessions. The first page load of each browser process often timed out in `Page.goto`, so the first test of a run errored in setup several times, whichever test it was. `test_register_resend_and_activate` errored that way once and was not rerun.

Selenium was not run; the host has no chromedriver.

## Snapshot

The first snapshot resolved `parent_branch` to a stale local `selenium_standalone_package` and recorded 514 commits. The second, with `--base jmchilton/selenium_standalone_package`, is the right one.

```
created .../differential-review/snapshots/20261229T193027Z-implementation-cbc4f1de7ed8.json
  implementation @ cbc4f1de7ed8 vs jmchilton/selenium_standalone_package (merge-base 961cb7cc9378)
  since 20261229T193019Z-implementation-cbc4f1de7ed8:
    commits: 4 same, 0 rebased, 0 changed, 0 new, 510 dropped
    hunks:   17 carried, 2 changed, 2 new, 1163 dropped
```
