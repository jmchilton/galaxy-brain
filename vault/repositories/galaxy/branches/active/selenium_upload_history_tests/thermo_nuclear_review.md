Run via Claude Fable 5.2.

# Thermo-nuclear code quality review

The review found one structural problem and I fixed it: the upload helpers modeled a row's option checkboxes twice, once generically and once through a deferred-only path. The other findings are small, follow existing conventions of the files they are in, or would widen the branch, and I left them. The six affected tests pass under Playwright on the new head, `a06216753df`.

Acted on:
- **One way to set a row option.** `set_space_to_tab` and `set_deferred` both go through a new `UploadItem._set_option`, and `UploadItem.is_option_checked` reads the state. The four `_row_deferred_checkbox` / `_row_deferred_label` methods are gone.
- **Metadata is applied by the item.** `_UploadStaging._apply_metadata(item, metadata)` used nothing of the staging context; it is now `UploadItem.apply_metadata(metadata)`.
- **Option names are typed.** `UploadRowOption` is a `Literal` of the four option names the `row_option_*` targets take.

Not acted on:
- **`stage_local_file` and `stage_local_files` share two lines.** Folding them would add a helper for a two-line body, and the single-file method takes metadata while the multi-file one does not.
- **`set_file_input` takes `str | list[str]`.** It mirrors Playwright's `set_input_files`, and the Selenium branch is one expression. A second method would duplicate the backend switch.
- **`navigate_to_archived_histories` repeats `home()` plus the Histories activity click.** Three other helpers in `navigates_galaxy.py` repeat the same two lines; a shared opener would be a refactor of base code outside this branch's tests.
- **`history_panel_archive(screenshot_name=None)`.** An optional screenshot name is the file's convention (`rule_builder_set_mapping`, `storage_dashboard_cleanup`).
- **The `apply_metadata` if-chain.** A loop over the keys with `getattr` would be shorter but would hide the setter order and the key-to-method mapping.
- **The same `upload-row-N-options` attribute in three Vue files.** It follows the `-name`, `-extension`, `-dbkey` and `-remove` ids already repeated in those files. Sharing the row markup is a product refactor.
- **File sizes.** `upload_activity_helpers.py` (1094 lines at the base), `navigates_galaxy.py` and `navigation.yml` were all over 1000 lines at the base. This pass takes the helpers file from 1114 lines to 1106.
- **Integration test not rerun.** `test_inactive_user_cannot_upload` stages paste content with no metadata, so it runs none of the changed code, and its commit is unchanged.
- **Selenium backend not run** (no chromedriver on the host).

Behavior changes to the helpers, none to the product:
- `set_deferred` now waits for the checkbox to reach the requested state, as `set_space_to_tab` already did.
- `set_deferred` outside the paste-links method used to raise an `AssertionError` at once. It now times out on the `deferred-toggle` selector of that row. In the inline workflow context it used to be refused outright; it now works wherever the option is rendered.

Scope ideas, not implemented:
- Add the `upload-row-N-*` ids to `RemoteFilesUpload.vue`, so metadata on remote-file rows works (already recorded in `codex_review.md`).
- A test for turning off "to POSIX lines", which would use the `to-posix-lines` option through `_set_option` with a one-line setter (already recorded in `test_challenges_debrief.md`).
- A shared "open the Histories activity" helper in `navigates_galaxy.py` for the four places that repeat it.

No product bug found.

## Details

### Commits

Diff base `961cb7cc937`. Nothing was pushed. Only `lib/galaxy/selenium/upload_activity_helpers.py` changed, in the Spaces→Tabs commit; the two later commits have new SHAs from the autosquash.

| Before | After | Test | Changed in this pass |
|---|---|---|---|
| `d34f8988b4a` | `d34f8988b4a` | `test_inactive_user_cannot_upload` | no |
| `d9222e4a883` | `10035cb4df6` | `test_paste_content_spaces_to_tabs` | row option helpers |
| `4326d3a92a3` | `da8b850c099` | `test_upload_files_from_one_selection` | no |
| `1ac35e66c05` | `a06216753df` | `test_archive_current_history` | no |

### Findings

1. **Structural: two models for the same row option checkbox** (`upload_activity_helpers.py`). The polish pass added generic `row_option_checkbox` / `row_option_label` targets taking an option name, but only Spaces→Tabs used them directly. Deferred kept its own virtual pair, `_row_deferred_checkbox` and `_row_deferred_label`: defined on `_UploadStaging` to raise, overridden on `UploadContext` to check the method id and then call the generic accessors. One of the pair returned an element and the other a target. `set_space_to_tab` and `set_deferred` were then two copies of "read the checkbox, click the label if it differs", one with a wait and one without. Fixed: one `_set_option(option, checked)` with the wait, two one-line public setters, and `PasteLinksContext._staged_dataset_states` reads through `UploadItem.is_option_checked("deferred")`. The method-id guards went with the deleted methods. They encoded which upload method renders which option, which the DOM already answers, and the base-class version refused deferred in the inline context for no DOM reason.

2. **Boundary: `_apply_metadata` lived on the staging context** but took an item and only called the item's setters. Moved to `UploadItem.apply_metadata`; `_create_item` and `stage_paste_links` call it.

3. **Type contract: the option name was a bare `str`** whose legal values were listed only in a `navigation.yml` comment. Added `UploadRowOption = Literal[...]` and used it for `_set_option`, `is_option_checked` and the two accessors. The four names still also appear in `UploadTableOptionsCell.vue`'s `toggleTestIds`; that map is typed `Record<UploadOptionKey, string>`, so a new option cannot be added there without a test id.

4. **Checked and fine:**
   - `UploadTableOptionsCell.vue`: the `Record` replaces an if-chain that returned `undefined` for two of four keys. Simpler and exhaustive.
   - `navigation.yml`: the two generic row option targets replaced two `nth-child` targets; `histories.archive` and the archived-tab selectors are flat and use ids and classes.
   - The four tests are short, use components and helpers only, and verify over the API. Nothing to restructure.
   - `stage_local_files` returns the items and takes no unused parameters.

5. **Considered and declined** as listed under "Not acted on" above.

### Test runs

Playwright, headless, one process, regular servers (Galaxy :8090, Vite :5180), on the working tree whose content is the final head `a06216753df` (the autosquash only moved the change into its commit; `git diff` between the tested tree and the head is empty).

Passed (6), 9m42s: `test_paste_content` (warm-up), `test_paste_content_spaces_to_tabs`, `test_deferred_upload`, `test_deferred_list_upload` (`test_upload_activity.py`), `test_upload_files_from_one_selection`, `test_upload_deferred` (`test_uploads.py`). These cover `_set_option` for both options, `apply_metadata` through `_create_item` and `stage_paste_links`, and `_staged_dataset_states`.

Not run: `test_archive_current_history` and the integration test, which use none of the changed code. `test_multiple_paste_links` cannot run on this host (`test-data/2.txt` is missing, as the polish debrief records).

`ruff` and `black --check` pass. `mypy` on `upload_activity_helpers.py` reports 11 "Returning Any" notes before and after. Each of the four commits' version of the file compiles.

The regular servers are still up. Client files were touched after the autosquash.
