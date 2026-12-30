Run via Claude Fable 5.2.

Eight refactor and test-infrastructure commits sit on the base ahead of eleven one-test commits; this pass moved one misplaced class between two leading commits, moved the Histories commit to the end of the leading group, and corrected three commit messages, leaving the tree byte-identical to the previous head `69245afe5c4`.

# Refactor baseline evaluation

## Result

Diff base `bdcf3575aba`, new head `b490ca61c86`. Nothing was pushed.

| # | Commit | Kind | What it holds |
|---|---|---|---|
| 1 | `32e43f4a63b` Apply upload metadata in one place, on the upload item | refactor | `UploadItem.apply_metadata`; `stage_paste_links` and `_create_item` call it instead of each walking the metadata keys. |
| 2 | `e680db23ebe` Select upload row options by a row test id, not table position | refactor | `upload-row-N-options` on the options cell of the local file, paste content and paste links tables; a test id for every option checkbox; `row_option_checkbox` / `row_option_label` replacing the two `paste_links_row_deferred_*` targets (and the `core.deferred` tour's use of one); `UploadRowOption`, `_set_option`, `is_option_checked`, `is_row_option_checked` and `_toggle_checkbox` replacing the four `_row_deferred_*` methods. |
| 3 | `c7062434ae3` Find the local file input through its navigation target | refactor | `stage_local_file` uses `upload_activity.local_file_input` instead of `#local-file-input`. |
| 4 | `9d580e20d82` Give remote file upload rows the row test ids of the other upload methods | test infrastructure | Name, extension, dbkey, options and remove test ids in `RemoteFilesUpload.vue`; `UrlUploadContext`, the base `PasteLinksContext` and `RemoteFilesContext` share for reading which staged rows are deferred. |
| 5 | `8f49264ae34` Add test ids and a helper for the upload table's toggle-all checkboxes | test infrastructure | `uploadOptionTestIds.ts`, shared by the row and header checkboxes; `<option>-toggle-all` ids; `header_option_checkbox` / `header_option_label`; `toggle_all_option()`. |
| 6 | `ceead4c1920` Share the upload screenshot helper through UsesUploadActivity | refactor | `_screenshot_when_startable` moves from one test class to `upload_screenshot_when_startable`, and clears tooltips first. |
| 7 | `bd3ef618d20` Wait for an upload row's datatype and genome selects to be enabled | test infrastructure | `row_extension_select` / `row_dbkey_select` match only an enabled select; `_set_select` shared by `set_extension` and `set_dbkey`. |
| 8 | `9040ffc6bfb` Open the Histories activity through one navigation helper | refactor | `navigate_to_histories_activity`, called by the three existing Histories navigation helpers. |
| 9-19 | eleven "Test ..." commits, in their previous order | test | One test each, with only the metadata key, setter, target or one-line selector hook that test alone introduces. |

Commits 1-7 are the upload helpers and selectors; commit 8 is the only history one. All eight come before the first test, so they can be split into their own PR without reordering.

## What this pass changed

- **`UrlUploadContext` moved from commit 2 to commit 4.** In commit 2 it was a base class with one subclass, and its comment named `toggle_all_option()`, which does not exist until commit 5. Commit 2 now only changes `PasteLinksContext._staged_dataset_states` to read through `is_row_option_checked`. Commit 4, which gives remote file rows the options test id that lookup needs, introduces the class and moves the method into it. Commit 5 adds `toggle_all_option()` to the comment.
- **The Histories navigation commit moved from sixth to eighth**, so the seven upload commits are together. It touches only `navigates_galaxy.py` and nothing in the other leading commits depends on it.
- **Three message bodies corrected**, subjects and trailers unchanged:
  - Commit 2 now mentions the `core.deferred` tour change, `is_row_option_checked` and `_toggle_checkbox`.
  - Commit 4 now says why `UrlUploadContext` appears there.
  - The inactive-user test commit now mentions the `upload-file-error` test id as well as the `progress_error` target.

The other sixteen commits were cherry-picked unchanged, with their author dates.

## What was checked and left alone

- **Test commits carry no shared infrastructure.** Each adds its test plus at most one `UploadMetadata` key with its setter and `apply_metadata` branch (Spaces→Tabs, POSIX lines, Auto-decompress), one helper it is the first to need (`stage_local_files` with `set_file_input` taking a list; `history_panel_archive` and `navigate_to_archived_histories`; `histories_unarchive` and `_archive_non_current_history`), or targets for existing ids. Three test commits (Spaces→Tabs on pasted links, toggle-all deferred, remote file metadata) are the test alone.
- **Helpers shared by later tests stay in the first test that uses them.** `navigate_to_archived_histories` is used by all three archive tests and `_archive_non_current_history` by two. Each has no caller until that first test, so a leading commit for it would add dead code.
- **One-line selector hooks stay with their test.** The `upload-file-error` test id and the `history archived message` data-description each serve one test. The multi-file hooks (remote row ids, toggle-all ids) lead, though each has only one test so far, because they complete a helper API that already existed (`stage_remote_file` metadata, row options) and include a client refactor.
- **Base behaviour is not fully restored by commit 2**, as in the first round: `set_deferred` waits for the checkbox to change, and a row without a Deferred option times out on the selector instead of raising at once. The message says so.

## Checks

- `git diff 69245afe5c4 HEAD` is empty and both commits have the same tree. The safety ref `selenium_upload_history_tests_pre_baseline2` and the temporary worktree are removed. `selenium_upload_history_tests_alt_original_scope` was not touched.
- The tree after the eight leading commits is identical to the tree after the old eight, and the tree after commit 5 is identical to the old commit 5's.
- At each of the nineteen commits, the Python files it touches compile and pass `ruff check`, `black --check` and `isort --check`.
- Every function, class, navigation target and test id a commit adds was searched for in each earlier commit (`lib/galaxy/selenium`, `lib/galaxy_test`, `test/integration_selenium`, `client/src`, `config/plugins/tours`): none appears before the commit that defines it. Every method a commit's added Python calls has a definition at that commit, and the tour's `row_option_label` target exists in the commit that switches the tour to it.
- No browser tests, servers or client builds were run in this pass, and client lint (prettier, eslint, vue-tsc) was not run per commit. Only commit 2 and commit 4 have intermediate content that differs from the previous history, both in `upload_activity_helpers.py`.
