Run via Claude Fable 5.2.

# Polish E2E tests debrief

Second hardening round, on the expanded branch: I gave the upload error row a test id, shared the "screenshot when startable" helper across the upload test classes and made it clear tooltips, and added staged-table screenshots to the four upload tests that had none.

The eleven tests already used `navigation.yml` targets throughout, with no raw selectors and no sleeps of their own, so the changes are small. All eleven pass under Playwright on the new head, `6b8bef26025` (18 commits). Nothing was pushed.

Acted on:
- **Upload error selector.** `upload_activity.progress_error` matched `.upload-progress-view .error-message`, a styling class that `GalaxyWizard.vue` also uses. The error line in `UploadFileRow.vue` now has `data-test-id="upload-file-error"` and the target matches that. `test_inactive_user_cannot_upload` reads the text with `wait_for_text()`.
- **Shared screenshot helper.** `_screenshot_when_startable` lived on `TestUploadActivityDataLibrary`, so the other upload test classes couldn't call it. It is now `upload_screenshot_when_startable` on `UsesUploadActivity`, next to `upload_context`, in a new leading commit. Its one sleep was already there and keeps its comment.
- **Tooltips in screenshots.** The Spaces→Tabs and toggle-all screenshots showed the tooltip of the checkbox just clicked, covering the row beside it. The shared helper now calls `clear_tooltips()` first.
- **Screenshots.** Four tests had none: `test_upload_files_from_one_selection`, `test_paste_content_without_posix_lines`, `test_upload_without_auto_decompress` and `test_upload_from_remote_file_source_with_metadata`. The two advanced-mode tests are the only UI tests over the POSIX and Auto-decompress row options. Each now captures its staged table before starting.

Not acted on:
- **Archive wizard button.** `.history-archive-wizard .archive-history-btn` is a class in `HistoryArchiveSimple.vue`. The export variant of the wizard uses an id of the same name instead, so the target only covers the simple wizard, which is the one the test uses.
- **Archived tab and card actions.** `#histories-archived-tab .nav-link.active` and the `g-card-action-<action>-history-` id prefixes are stable ids. The earlier review recorded why the card targets match on a prefix.
- **`set_advanced_mode` has no wait after its click.** It is base code. The row option helpers that follow wait for their checkbox, which only exists once advanced mode is on.
- **`test_paste_links_spaces_to_tabs` has no screenshot.** The toggle-all test already captures the same table.
- **Staged table scrolled sideways in screenshots.** See "Observations".
- **Selenium backend not run.** The host has no chromedriver.

No product bug found.

## Details

### Commits

Diff base `bdcf3575aba`. The first six commits are unchanged. One commit is new and the eleven test commits have new SHAs from the autosquash; seven of them changed in content.

| Before | After | Commit | Changed in this pass |
|---|---|---|---|
| | `b1d84c4936e` | Share the upload screenshot helper through UsesUploadActivity | new |
| `a6ab3e1d827` | `08f572b4f18` | `test_inactive_user_cannot_upload` | error test id, target, `wait_for_text` |
| `d171ef8cfc2` | `a62545f5be0` | `test_paste_content_spaces_to_tabs` | shared screenshot helper |
| `3120ed6335c` | `33b7c010bbc` | `test_upload_files_from_one_selection` | screenshot |
| `a0660129f4b` | `f729035e90c` | `test_archive_current_history` | no |
| `f726f367ee3` | `237f83f85e4` | `test_paste_content_without_posix_lines` | screenshot |
| `f6d628b9e72` | `3da7c0981a6` | `test_upload_without_auto_decompress` | screenshot |
| `a3e6a2c372d` | `6c67ae278e0` | `test_paste_links_spaces_to_tabs` | no |
| `4e808284523` | `233bd5864ee` | `test_paste_links_toggle_all_deferred` | shared screenshot helper |
| `e74a738bec3` | `c1c41c3980c` | `test_upload_from_remote_file_source_with_metadata` | screenshot |
| `43398ae80b2` | `240b44b26d2` | `test_unarchive_history` | no |
| `24c1e6766a5` | `6b8bef26025` | `test_archived_history_set_as_current_shows_notice` | no |

### Client change

One attribute, in `client/src/components/Panels/Upload/UploadFileRow.vue`: `data-test-id="upload-file-error"` on the `v-if="props.file.error"` line. No behavior changes. Nothing else in the repository used `progress_error` or the old selector.

### What I checked and left alone

- **Newer helpers.** `toggle_all_option`, `is_row_option_checked`, `set_to_posix_lines`, `set_auto_decompress`, `_set_option`, `histories_unarchive`, `navigate_to_histories_activity`, `navigate_to_archived_histories` and `history_panel_archive` all go through `navigation.yml` targets and end on a state wait (`_wait_on` or a SmartTarget wait).
- **Newer targets.** `row_option_*` and `header_option_*` use test ids. `history_panel.archived_message` uses a `data-description`. The remote-file row ids follow the `upload-row-N-*` pattern of the other three methods.
- **Sleeps.** None in the eleven tests. The only sleep in code the branch touches is the one in the screenshot helper, moved as is with its comment.

### Observations

Not bugs, and not changed:
- **The staged upload table is wider than its panel at the default 1280px test viewport.** Clicking a row option scrolls the table sideways, so the screenshots show the options but not the name column, and for paste content not the pasted text. A user at that width has to scroll the same way to reach the options.
- **In advanced mode the header's "Auto-decompress" label is cut off** ("Auto-decompre") while the row's label is not. Visible in `upload_local_file_auto_decompress_off.png`.

### Scope candidates

One, not implemented: archiving a history with an export record (`HistoryArchiveExportSelector`), the other variant of the archive wizard. It needs a Galaxy configured for exports, so it would be an integration test.

### Test runs

Playwright, headless, one process at a time, on head `6b8bef26025`, client files touched after the last autosquash.

- Regular servers: `test_upload_simplest` (warm-up), the two new `test_uploads.py` tests, the four new `test_upload_activity.py` tests, the two data library tests that use the moved helper, and the three `test_history_archive.py` tests: 12 passed.
- Integration, own Galaxy on :8190 behind Vite on :5280: `test_user_activation.py` (2) and `test_upload_activity_remote_files.py` (4): 6 passed.
- A first attempt failed three tests with `AttributeError`: I had called `_screenshot_when_startable` from a class that doesn't define it. That is what led to moving the helper.
- `ruff`, `black --check` and `isort --check` pass on the changed Python files; `prettier --check` and `eslint` pass on `UploadFileRow.vue`. `mypy` on `upload_activity_helpers.py` reports the same 11 "Returning Any" notes for the target accessors and nothing for the new method.

I looked at four of the upload screenshots from the final runs (Spaces→Tabs, one selection, toggle-all, remote metadata): no tooltip is left over the rows and Start is enabled in each. The screenshots are in `~/.gxt/selenium_upload_history_tests/shots3/`.

The working tree is clean and the regular servers (Galaxy :8090, Vite :5180) are back up.
