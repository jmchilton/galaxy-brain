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

## Snapshot

```
created .../differential-review/snapshots/20261229T223508Z-implementation-4818339b5515.json
  implementation @ 4818339b5515 vs origin/dev (merge-base bdcf3575aba4)
  since 20261229T193027Z-implementation-cbc4f1de7ed8:
    commits: 0 same, 0 rebased, 3 changed, 14 new, 1 dropped
    hunks:   6 carried, 10 changed, 30 new, 5 dropped
    new     32e43f4a63b8 Apply upload metadata in one place, on the upload item
    new     bdbe131e3bca Select upload row options by a row test id, not table position
    new     b44999ffddb8 Find the local file input through its navigation target
    new     b95e984ef809 Give remote file upload rows the row test ids of the other upload methods
    new     db0fa165b1cf Add test ids and a helper for the upload table's toggle-all checkboxes
    new     33f34d3455ad Open the Histories activity through one navigation helper
    changed a6ab3e1d8273 Test that an inactive user's upload fails with the activation error (1 differing hunk)
    new     d171ef8cfc21 Test pasting content with Spaces→Tabs from the Upload panel
    changed 3120ed6335c7 Test uploading several local files picked in one selection (2 differing hunks)
    changed a5df24e3141e Test archiving the current history from History options (2 differing hunks)
    new     308b12864648 Test pasting content with POSIX line conversion turned off
    new     905ea221e1b3 Test uploading a gzipped file with Auto-decompress turned off
    new     1a31cf8aa2db Test Spaces→Tabs on one of several pasted links
    new     14c994acb54e Test deferring every pasted link from the upload table header
    new     ed89223df886 Test uploading from a remote file source with row metadata
    new     282226bbce3c Test unarchiving a history from Archived Histories
    new     4818339b5515 Test that an archived history set as current shows the archived notice
```

# Second re-scope

The second [scope evaluation](earlier_drafts/2/scope_evaluation.md) recommended one more test, and it is implemented: `test_upload_from_remote_file_source_deferred`, in its own commit after the remote metadata test. The branch is twenty commits. John had accepted a second expansion in advance, so the branch was not parked.

The state before it is kept as the alt [`selenium_upload_history_tests_alt_first_expansion`](alts/first_expansion.md).

The test stages `a` from the Posix file source with Deferred checked, starts through `start_and_wait_for_uploaded_hids`, and asserts through the API that the dataset is `deferred` and that its one source URI is `gxfiles://posix_test/a`. It needed no client, selector or helper change. Round two had fixed the remote context's wait for a deferred row, and nothing committed went through that path.

Run with Deferred off, it failed at `assert 'ok' == 'deferred'`. Run staging another file, it failed at the source URI. With the rest of its class under Playwright: 5 passed.

The [second re-scope review](subagents/rescope2_review.md) found nothing blocking. The third [scope evaluation](scope_evaluation.md) recommends keeping the branch as implemented.
