Run via Claude Fable 5.2.

# Polish E2E tests debrief

I replaced the layout-based row option selectors with a row test id on the upload options cell, moved the last raw selector in the touched helpers into `navigation.yml`, added a wait after the Spaces→Tabs click, and added screenshots to the archive and Spaces→Tabs tests.

Acted on:
- **Row option selectors.** The options cell of each staged upload row now carries `data-test-id="upload-row-N-options"` (local file, paste content, paste links). Two generic targets, `row_option_checkbox` and `row_option_label`, take a row and an option name. They replace the branch's `tr:has(...)` Spaces→Tabs targets and the base's two `tr:nth-child` deferred targets.
- **Wait after toggling.** `set_space_to_tab` now waits for the checkbox to reach the requested state after the click.
- **Raw selector.** `stage_local_file` and `stage_local_files` used `wait_for_selector("#local-file-input")`; both now use the existing `upload_activity.local_file_input` target.
- **Screenshots.** The archive test is the only UI test over the archive wizard, so it now captures `history_archive_wizard`, `history_archive_archived` and `histories_archived_list`. `history_panel_archive` takes an optional `screenshot_name` for the first. The Spaces→Tabs test captures `upload_activity_paste_content_spaces_to_tabs` before starting.

Not acted on:
- **`set_deferred` has no post-click wait.** It is base code and its tests pass; I left its behaviour alone and only changed the selectors it resolves.
- **Remote files rows.** `RemoteFilesUpload.vue` has no `upload-row-N-*` ids at all, so I did not add the options id there alone.
- **Archive selectors.** `.history-archive-wizard .archive-history-btn`, `#history-archived-alert` and `#histories-archived-tab` are stable ids and classes already; no DOM change needed.
- **No sleeps** exist in the four tests or their helpers, so there was nothing to replace.
- **Integration test not rerun.** `test_inactive_user_cannot_upload` and its commit are unchanged, and it stages paste content without metadata, so none of the changed code paths run in it.
- **Selenium backend not run** (no chromedriver on the host).

No product bug found. One observation, not confirmed as a bug: in the Spaces→Tabs screenshot at the default 1280px viewport the staged-items table is scrolled sideways after the option click, so the name column and the pasted text are out of view.

## Details

### Commits

Diff base `961cb7cc937`. Nothing was pushed.

| Before | After | Test | Changed in this pass |
|---|---|---|---|
| `d34f8988b4a` | `d34f8988b4a` | `test_inactive_user_cannot_upload` | no |
| `7a1f6e2598d` | `d9222e4a883` | `test_paste_content_spaces_to_tabs` | row option test ids, generic targets, wait, screenshot |
| `671259c1c84` | `a3acd405251` | `test_upload_files_from_one_selection` | `local_file_input` target |
| `1aeb51ab019` | `038bfbbb6ef` | `test_archive_current_history` | screenshots |

### Client change

`LocalFileUpload.vue`, `PasteContentUpload.vue` and `PasteLinksUpload.vue` pass `:data-test-id="`upload-row-${index + 1}-options`"` to `UploadTableOptionsCell`, which lands on its root element. This follows the existing `upload-row-N-name`, `-extension`, `-dbkey` and `-remove` ids. No behaviour changes.

### Test runs

Playwright, headless, one process, on the final head `038bfbbb6ef` with regular servers (Galaxy :8090, Vite :5180), client files touched after the autosquash.

Passed (8): `test_paste_content`, `test_paste_content_spaces_to_tabs`, `test_deferred_upload`, `test_deferred_list_upload` (all `test_upload_activity.py`), `test_upload_files_from_one_selection`, `test_upload_deferred`, `test_upload_simplest` (`test_uploads.py`), `test_archive_current_history`.

Failed (1): `test_upload_activity.py::test_multiple_paste_links`, with `TestDataNotFoundError: Failed to find test file 2.txt`. It fails in its first lines, before any UI step. `test-data/2.txt` is not in the tree at the base either, so this is the host's test data, not this branch. It was in the list only as extra coverage for the deferred selectors; that means setting deferred on one row of several through `stage_paste_links` metadata was not exercised locally. The single-row deferred toggle and reading deferred state back from rows were (`test_deferred_upload`, `test_deferred_list_upload`, `test_upload_deferred`).

An earlier run of the same changes before squashing passed 6 of 6, but I ran a `git stash` briefly during it, so I am not counting it.

`ruff`, `black --check`, `prettier --check` and `eslint` pass on the changed files. `mypy` on `upload_activity_helpers.py` shows the same "Returning Any" notes as before for the target accessors (12 before, 13 after: one for the added accessor).

The regular servers are still up.
