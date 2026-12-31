Run via Claude Fable 5.2.

# Thermo-nuclear code quality review

Second hardening round, over the whole diff `bdcf3575aba..HEAD` (the first round's review saw only the original seven commits). The review found three places where the helpers repeated one idea in two shapes and one test helper that set up through the UI for no reason; I fixed all four. The rest are small, follow the conventions of the files they are in, or would widen the branch, and I left them. Both Codex findings were correct and are fixed here too. All tests pass under Playwright on the new head, `69245afe5c4` (19 commits). Nothing was pushed.

Acted on:
- **One way to flip an option checkbox.** `UploadItem._set_option` and `toggle_all_option` each had their own copy of "read the input, click its label, wait for the input to change". Both now call `_UploadStaging._toggle_checkbox(checkbox, label, what)`.
- **One base class for the upload methods that offer Deferred.** `UrlUploadContext` holds the "read each row's Deferred checkbox" version of `_staged_dataset_states`; `PasteLinksContext` and `RemoteFilesContext` inherit it. See "Codex findings fixed here".
- **One lookup for a row's selects.** `set_extension` and `set_dbkey` were the same two lines twice; both go through `UploadItem._set_select`, and the two row targets only match an enabled select. See "Codex findings fixed here".
- **Archive test setup through the API.** `_archive_non_current_history` created and named a history in the panel, then created a second one in the panel so the first was no longer current. It now calls `dataset_populator.new_history(name)`, which does not change the current history, and archives that.

Not acted on:
- **Test id stems as a field of the option model.** `uploadOptionTestIds.ts` is a second per-option table beside `uploadOptionDefinitions` in `uploadOptionModel.ts`, which already holds each option's label and tooltips. Moving the stem there would delete the new file. I left it: the map is typed `Record<UploadOptionKey, string>` so it cannot miss an option, its only two consumers sit beside it, and it keeps test hooks out of the product's option model. Listed as a scope idea.
- **Four one-line option setters and the `apply_metadata` if-chain.** A loop with `getattr(self, f"set_{key}")` would be shorter, but it hides the key-to-method mapping and the order the setters run in.
- **`stage_local_file` and `stage_local_files` share two lines.** The single-file method takes metadata and returns one item; the multi-file one returns a list. Folding them adds a helper for a two-line body.
- **`set_file_input` takes `str | list[str]`.** It mirrors Playwright's `set_input_files`; a second method would duplicate the backend switch.
- **`BaseUploadContext.is_row_option_checked` only delegates.** Every public method of the method-specific contexts delegates to the wrapped `UploadContext`; that is the file's design.
- **`history_panel_archive(screenshot_name=None)`.** An optional screenshot name is the convention in `navigates_galaxy.py`.
- **The new tests use both `start()` plus `history_panel_wait_for_hid_ok` and `start_and_wait_for_uploaded_hids()`.** Both were already in these test files. In the toggle-all test the explicit deferred wait is the assertion.
- **`upload-row-N-options` is written out in four Vue files.** It follows the `-name`, `-extension`, `-dbkey` and `-remove` ids beside it. Sharing the row markup is a product refactor.
- **File sizes.** `upload_activity_helpers.py` was 1094 lines at the base and is 1164 now; `navigates_galaxy.py` and `navigation.yml` were also over 1000 at the base. Splitting the helpers file (items, staging, method contexts, zip and rule import) is a refactor of base code that the branch's tests don't need.
- **Selenium backend not run.** The host has no chromedriver.

Already decided and not reopened: the inline workflow upload context's page-wide selectors, and staged-row handles indexed by staging order.

No product bug found.

## Codex findings fixed here

Both were verified against the code first, and both were right.

**(a) A deferred remote file made `start_and_wait_for_uploaded_hids()` wait for `ok`.** `RemoteFilesUpload.vue` uses `urlUploadOptionVisibility`, the same as paste links, so its rows offer Deferred, and since the row test ids reached that table `set_deferred` and `toggle_all_option("deferred")` work there. `RemoteFilesContext` still inherited the base `_staged_dataset_states`, which returns `ok` for every row. The fix is `UrlUploadContext`, named after the client's `urlUploadOptionVisibility`: the base class for the two methods that have Galaxy fetch from a URL, holding the one implementation that reads the rows.

The class and `PasteLinksContext`'s move onto it are in "Select upload row options by a row test id". `RemoteFilesContext`'s switch to it is one commit later than asked, in "Give remote file upload rows the row test ids of the other upload methods": before that commit the remote table has no `upload-row-N-options` test id, so reading its rows there would have timed out and broken the existing remote-file tests at that commit.

I checked the fix with a temporary test that staged a remote file with `{"deferred": True}` and called `start_and_wait_for_uploaded_hids()`: it returned `[1]` and the dataset's state was `deferred`. That also shows the old code would have timed out. The test is not committed; it is a scope candidate below.

**(b) `set_extension` and `set_dbkey` could click a select that was still disabled.** All four staged tables (local file, paste content, paste links, remote files) pass `:disabled="!configurationsReady"` to each row's extension and dbkey cells, so this applied to every method, not only remote files. The `row_extension_select` and `row_dbkey_select` targets now end in `.single-item-selector:not(.multiselect--disabled)`, the form `composite_type_enabled_dropdown` already uses, so the existing `wait_for_visible()` waits for an enabled select. Both setters share `_set_select`. This is a new leading commit, "Wait for an upload row's datatype and genome selects to be enabled", since it changes base helper code. The target names are unchanged and only the helpers use them (grepped `config/`, `lib/`, `test/`, `client/src`, `doc/`), so no tour is affected.

## Details

### Commits

Diff base `bdcf3575aba`. One commit is new; every commit after the first has a new SHA from the autosquash.

| Commit | Changed in this pass |
|---|---|
| `32e43f4a63b` Apply upload metadata in one place, on the upload item | no |
| `c1ec8d25911` Select upload row options by a row test id, not table position | `_toggle_checkbox`, `UrlUploadContext` |
| `aaa4e39b29c` Find the local file input through its navigation target | no |
| `b77dd1b4da1` Give remote file upload rows the row test ids of the other upload methods | `RemoteFilesContext(UrlUploadContext)` |
| `eded0d72cbe` Add test ids and a helper for the upload table's toggle-all checkboxes | `toggle_all_option` uses `_toggle_checkbox` |
| `8d7883f29ae` Open the Histories activity through one navigation helper | no |
| `b98d8b00e0b` Share the upload screenshot helper through UsesUploadActivity | no |
| `1421f704d59` Wait for an upload row's datatype and genome selects to be enabled | new |
| `0ff11981b98` … `f9116ee743a` (nine "Test ..." commits) | no |
| `1a8b7b25eb4` Test unarchiving a history from Archived Histories | `_archive_non_current_history` through the API |
| `69245afe5c4` Test that an archived history set as current shows the archived notice | no |

The helpers file compiles and passes `ruff --select F` at every commit.

### Findings

1. **Structural: the checkbox idiom existed twice** (`upload_activity_helpers.py`). A `GCheckbox` input takes no click, so the helpers click its label and wait for the input. `_set_option` did that for a row and `toggle_all_option` for the header, each with its own `_wait_on`, one waiting for a target value and the other for a change. Fixed with `_toggle_checkbox`, which waits for a change; `_set_option` calls it only when the state differs. The timeout messages now say "to be checked" or "to be unchecked".

2. **Structural: which methods offer Deferred was encoded on one subclass.** Finding (a) above. The client has one function for it, shared by two methods; the helpers now have one class for it, shared by the same two.

3. **Duplication and a missing wait in the row selects.** Finding (b) above.

4. **Tests: UI setup that the test doesn't need.** `test_unarchive_history` and `test_archived_history_set_as_current_shows_notice` each spent two panel interactions to get a named, archived, non-current history. The API creates one directly, and a history created through the API is only made current for an anonymous user (`HistoriesService.create`). The first round's debrief kept the UI setup "because the tests need the panel on a known history"; neither test does. `test_archive_current_history` still creates its history in the panel, since archiving the current history is its subject.

5. **Boundary: three spellings of the four options.** The client keys are camelCase (`spaceToTab`), the test id stems dashed (`space-to-tab`), and the `UploadMetadata` keys snake_case (`space_to_tab`, the API's spelling). Each belongs to its layer, and `UploadRowOption` types the one the helpers pass around. Left as is.

6. **Checked and fine.**
   - `navigates_galaxy.py`: `navigate_to_histories_activity` removed three copies of the same two lines; `history_panel_archive`, `navigate_to_archived_histories` and `histories_unarchive` are flat and each ends on a state wait.
   - `navigation.yml`: the generic `row_option_*` and `header_option_*` targets replaced two `nth-child` targets; the tour that used one of those was updated in the same commit.
   - `UploadTableOptionsCell.vue` and `UploadTableOptionsHeader.vue`: the test id map replaced an if-chain that returned `undefined` for two of four keys.
   - The eleven tests are short, use components and helpers only, and check results over the API.

### Scope ideas, not implemented

- **A test that defers a remote file** (row option or header toggle) and checks the dataset ends `deferred`. The temporary test described above passed, so it is one small integration test in `test_upload_activity_remote_files.py`.
- **Test id stem as a `testId` field of `UploadOptionDefinition`**, replacing `uploadOptionTestIds.ts`.
- **A wait at the end of `set_advanced_mode`** (base code): it clicks and returns, relying on the next helper to wait for an advanced-only control.
- **Splitting `upload_activity_helpers.py`** into items and staging, method contexts, and the zip and rule import contexts.

### Test runs

Playwright, headless, one process at a time, on head `69245afe5c4`, client files touched after the autosquash.

- Regular servers: all of `test_uploads.py`, `test_upload_activity.py` and `test_history_archive.py`: 41 passed.
- Integration, own Galaxy on :8190 behind Vite on :5280: `test_user_activation.py` (2) and `test_upload_activity_remote_files.py` (4, plus the temporary deferred test): 7 passed.
- `ruff`, `black --check` and `isort --check` pass on the two changed Python files; `prettier --check` passes on `navigation.yml`. `mypy` on `upload_activity_helpers.py` reports the same 11 "Returning Any" notes for the target accessors as before.

The working tree is clean, the temporary test is gone, and the regular servers (Galaxy :8090, Vite :5180) are back up.
