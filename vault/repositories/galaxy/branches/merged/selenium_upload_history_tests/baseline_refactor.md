Run via Claude Fable 5.2.

Eight refactor and test-infrastructure commits sit on the base ahead of twelve one-test commits; this pass moved no code, since the structure already held for all twenty, and corrected four commit message bodies, leaving the tree identical to the previous head `fe0f2c577c3`.

# Refactor baseline evaluation

## Result

Diff base `bdcf3575aba`, new head `9ae53f378dd`. Nothing was pushed.

| # | Commit | Kind | What it holds |
|---|---|---|---|
| 1 | `32e43f4a63b` Apply upload metadata in one place, on the upload item | refactor | `UploadItem.apply_metadata`; `stage_paste_links` and `_create_item` call it instead of each walking the metadata keys. |
| 2 | `e680db23ebe` Select upload row options by a row test id, not table position | refactor | `upload-row-N-options` on the options cell of the local file, paste content and paste links tables; a test id for every option checkbox; `row_option_checkbox` / `row_option_label` replacing the two `paste_links_row_deferred_*` targets (and the `core.deferred` tour's use of one); `UploadRowOption`, `_set_option`, `is_option_checked`, `is_row_option_checked` and `_toggle_checkbox` replacing the four `_row_deferred_*` methods. |
| 3 | `c7062434ae3` Find the local file input through its navigation target | refactor | `stage_local_file` uses `upload_activity.local_file_input` instead of `#local-file-input`. |
| 4 | `9d580e20d82` Give remote file upload rows the row test ids of the other upload methods | test infrastructure | Name, extension, dbkey, options and remove test ids in `RemoteFilesUpload.vue`; `UrlUploadContext`, the base `PasteLinksContext` and `RemoteFilesContext` share for reading which staged rows are deferred. |
| 5 | `8f49264ae34` Add test ids and a helper for the upload table's toggle-all checkboxes | test infrastructure | `uploadOptionTestIds.ts`, shared by the row and header checkboxes; `<option>-toggle-all` ids; `header_option_checkbox` / `header_option_label`; `toggle_all_option()`. |
| 6 | `c5830bbbbe1` Share the upload screenshot helper through UsesUploadActivity | refactor | `_screenshot_when_startable` moves from one test class to `upload_screenshot_when_startable`, which first rests the pointer on the new `upload_activity.method_heading` target and waits for tooltips to go. |
| 7 | `20c312c57b6` Wait for an upload row's datatype and genome selects to be enabled | test infrastructure | `row_extension_select` / `row_dbkey_select` match only an enabled select; `_set_select` shared by `set_extension` and `set_dbkey`. |
| 8 | `22eda846481` Open the Histories activity through one navigation helper | refactor | `navigate_to_histories_activity`, called by the three existing Histories navigation helpers. |
| 9-20 | twelve "Test ..." commits, in their previous order | test | One test each, with only the metadata key, setter, target or one-line selector hook that test alone introduces. |

Commits 1-7 are the upload helpers and selectors; commit 8 is the only history one. All eight come before the first test, so they can be split into their own PR without reordering.

## What this pass changed

Four message bodies, with subjects and trailers unchanged. Commits 1-5 keep their SHAs; commit 6 onward have new ones because commit 6's message changed.

- **Commit 6, the screenshot helper.** The body said the helper clears tooltips but not how. It now names the `upload_activity.method_heading` target and says why the pointer goes there and not to the centre of the page.
- **Commit 9, the inactive-user test.** The body described `progress_error` as scoped to the progress view. The target is the test id alone now, and the body says the test id is on the error message in the progress view.
- **Commit 11, several local files in one selection.** The body now mentions that `stage_local_files` refuses an empty list.
- **Commit 18, deferring a remote file.** The body now mentions the source-URI assertion.

The commits were rebuilt with `git commit-tree` from the existing trees, so the worktree never left the branch head and no file in it was rewritten.

## What was checked and left alone

- **This round's fixups are in the right commits.**
  - `method_heading` and the `clear_tooltips(...)` call are both in commit 6, which introduces `upload_screenshot_when_startable`. The first test to call the helper is commit 10.
  - `progress_error` as the test id alone is in commit 9, which introduces the target and the test id.
  - The empty-list assertion is in commit 11, which introduces `stage_local_files`.
  - The sorted-pairs comparison is in commit 15, its test's own commit.
  - The new test and its source-URI assertion are commit 18, which touches only the test file.
- **Test commits carry no shared infrastructure.** Each adds its test plus at most:
  - one `UploadMetadata` key with its setter and `apply_metadata` branch (commits 10, 13, 14);
  - one helper it is the first to need (`stage_local_files` with `set_file_input` taking a list in 11; `history_panel_archive` and `navigate_to_archived_histories` in 12; `histories_unarchive` and `_archive_non_current_history` in 19);
  - targets or a one-line selector hook for one test (9, 12, 19, 20).

  Four test commits (15, 16, 17, 18) touch only their test file.
- **Helpers shared by later tests stay in the first test that uses them**, as in round two: `navigate_to_archived_histories` (three archive tests) and `_archive_non_current_history` (two). Neither has a caller before that first test.
- **The new deferred test needs no new infrastructure.** `UrlUploadContext` on `RemoteFilesContext` has been in commit 4 since round two.
- **Base behaviour is not fully restored by commit 2**, as in the earlier rounds: `set_deferred` waits for the checkbox to change, and a row without a Deferred option times out on the selector instead of raising at once. The message says so.

## Checks

- The new head and `fe0f2c577c3` have the same tree (`99a75b9d042`), and each of the twenty commits has the same tree, author, author date and subject as the commit it replaces. The safety ref `selenium_upload_history_tests_pre_baseline3` is deleted. `selenium_upload_history_tests_alt_original_scope` and `selenium_upload_history_tests_alt_first_expansion` were not touched.
- At each of the twenty commits, the Python files it touches compile and pass `.venv/bin/ruff check`, `black --check` and `isort --check`.
- About fifty names the branch adds (functions, classes, navigation targets, test ids, metadata keys) were searched for in the added and removed lines of every commit. Each first appears in the commit that defines it, and no commit uses one that a later commit introduces.
- No browser tests, servers or client builds were run in this pass, and client lint (prettier, eslint, vue-tsc) was not run per commit. No file content changed.
