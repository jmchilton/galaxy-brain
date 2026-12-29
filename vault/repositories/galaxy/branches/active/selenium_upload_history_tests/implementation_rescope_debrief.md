# Re-scope debrief

The first [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended expanding, and all eleven of its items are implemented. The branch went from seven commits to seventeen on `dev` (`bdcf3575aba`), head `4818339b551`.

The original scope is kept as the alt [`selenium_upload_history_tests_alt_original_scope`](alts/original_scope.md).

## Added

Test infrastructure, in the leading commits:
- **Remote-file row test ids.** `RemoteFilesUpload.vue` rows get the `upload-row-N-*` ids the other three methods have, so row metadata works on them.
- **Header toggle-all.** `<option>-toggle-all` test ids on `UploadTableOptionsHeader.vue`, shared stems in a new `uploadOptionTestIds.ts`, `header_option_*` targets and `toggle_all_option`.
- **`navigate_to_histories_activity`**, used by the four helpers that opened the Histories activity themselves.

Tests, one per commit:
- `test_paste_content_without_posix_lines`
- `test_upload_without_auto_decompress`
- `test_paste_links_spaces_to_tabs`
- `test_paste_links_toggle_all_deferred`
- `test_upload_from_remote_file_source_with_metadata` (integration)
- `test_unarchive_history`
- `test_archived_history_set_as_current_shows_notice`

`test_archive_current_history` also checks that the current history moves off the archived one.

## Found along the way

- **A refactor broke Galaxy startup.** Removing `paste_links_row_deferred_label` left the stock `core.deferred` tour pointing at it, and Galaxy resolves tour components when it starts. The servers had been started before that commit, so earlier runs missed it. The tour now uses `row_option_label`, in the same commit, and `test_stock_tours::test_core_deferred` passes. The alt branch was rebuilt with the fix.
- **`test_multiple_paste_links` failing locally was the launcher.** `2.txt` lives in `galaxy-test-data`; with the default `GALAXY_TEST_FILE_DIR` fallback the test passes.

## Different from the recommendation

- The remote metadata test needed a builds file with `apiMel3`; the integration Galaxy only has `?`. The class writes one in `handle_galaxy_config_kwds`.
- The toggle-all test stages both links with one `stage_paste_links` call, because the paste box is hidden after the first Add.
- The card action targets match on the action id prefix inside the card. A child selector that repeats `${history_id}` after `${_}` raises `KeyError`.
- The archived-notice test checks the card's Current marker, not the panel's name. The panel has no `name display` hook for a history that can't be renamed.

## Tests

Each new test was run with what it exercises broken, and failed at its own assertion. On the re-scoped tree under Playwright:
- upload framework tests, new and touched: 10 passed;
- `test_upload_activity_remote_files.py`: 4 passed;
- `test_history_archive.py` (3) and one test each through the three refactored Histories helpers: 6 passed;
- after the review fixes: `test_deferred_upload`, `test_paste_links_toggle_all_deferred`, `test_multiple_paste_links`, `test_archive_current_history`, `test_upload_deferred`: 5 passed.

The [re-scope review](subagents/rescope_review.md) found nothing blocking.
