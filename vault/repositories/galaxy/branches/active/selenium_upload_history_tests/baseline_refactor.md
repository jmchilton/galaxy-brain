Run via Claude Fable 5.2.

Three refactor commits to the upload helpers were split out of the Spaces→Tabs and several-local-files test commits and placed on the base ahead of the four test commits; the final tree is byte-identical to the previous head `a06216753df`.

# Refactor baseline evaluation

## Result

Diff base `961cb7cc937`. Nothing was pushed.

| Commit | Kind | What it holds |
|---|---|---|
| `af84fca3a2f` Apply upload metadata in one place, on the upload item | refactor | `UploadItem.apply_metadata`; the two copies of the key-by-key block in `stage_paste_links` and `_create_item` call it. |
| `1433eaebfc1` Select upload row options by a row test id, not table position | refactor | `data-test-id="upload-row-N-options"` on the options cell in the three upload method views; the test-id map in `UploadTableOptionsCell.vue`; `row_option_checkbox` / `row_option_label` replacing the two `paste_links_row_deferred_*` targets; `UploadRowOption`, `UploadItem._set_option`, `is_option_checked` and `_row_option_*` replacing the four `_row_deferred_*` methods. |
| `f5e0dbd5705` Find the local file input through its navigation target | refactor | `stage_local_file` uses `upload_activity.local_file_input` instead of the raw `#local-file-input` selector. |
| `7f424ec5148` Test that an inactive user's upload fails with the activation error | test | Unchanged (was `d34f8988b4a`). |
| `6707c71e876` Test pasting content with Spaces→Tabs from the Upload panel | test | Now only `space_to_tab` in `UploadMetadata`, `set_space_to_tab`, its branch in `apply_metadata`, and the test (was `10035cb4df6`, 7 files; now 2 files, 19 added lines). |
| `2ad23eed499` Test uploading several local files picked in one selection | test | `set_file_input` taking a list, `stage_local_files`, and the test (was `da8b850c099`). It no longer changes `stage_local_file`. |
| `93e21a73f21` Test archiving the current history from History options | test | Unchanged (was `a06216753df`). |

All three refactor commits sit before the first test commit rather than directly before the test that uses them, so they can be split into their own PR against the base without reordering.

## Choices

- **Three commits, not one.** The metadata dedup, the row option selectors and the file input target are independent, and each is readable alone. The second is the only one that touches the client.
- **All four option test ids go in the refactor commit.** The base gave test ids to Deferred and Auto-decompress only. The refactor turns the if-chain into a map over every `UploadOptionKey`, so Spaces→Tabs and POSIX lines get their ids there. Splitting the map so that the Spaces→Tabs id arrived with its test would have meant an intermediate `Partial` map that the next commit rewrote.
- **`UploadRowOption` lists all four names in the refactor commit** for the same reason: the ids all exist from that commit on.
- **Base behaviour is not fully restored.** After the second refactor commit `set_deferred` waits for the checkbox to reach the requested state, and where a row has no Deferred option it times out on the selector instead of raising an `AssertionError` at once. Both were already true at the previous head (see `thermo_nuclear_review.md`); the commit message now says so. Keeping the old guard would have meant re-adding the method checks the generic selectors made unnecessary.
- **`set_file_input` taking a list stays in the test commit.** It has no caller until `stage_local_files`.
- **Commit messages.** The three test commits other than Spaces→Tabs keep their messages word for word. The Spaces→Tabs body described the shared metadata helper and the new test ids as its own; it now reads "Adds UploadMetadata space_to_tab and UploadItem.set_space_to_tab. apply_metadata takes it, so pasted links can set it too." All four keep their Co-Authored-By trailers and author dates.

## Checks

- `git rev-parse a06216753df^{tree} HEAD^{tree}` gives the same tree, `e38a84044e1`, and `git diff a06216753df HEAD` is empty.
- ruff, black and isort pass on every Python file each of the seven commits touches, checked against the file as of that commit.
- No commit refers to a helper or selector a later commit adds (grep of the helpers, tests and `navigation.yml` at each commit).
- With only the three refactor commits checked out (`f5e0dbd5705`), `test_uploads.py::TestUploads::test_upload_deferred` and `test_upload_activity.py::TestUploadActivity::test_deferred_upload` pass under Playwright, with `test_upload_simplest` as a warm-up (3 passed). A first attempt errored in setup on all three with `Page.goto: Timeout 30000ms exceeded`, straight after the client files were touched; the rerun passed with no change. The worktree is back on the branch head.
- The full E2E suite was not rerun, since the tree is unchanged. Client lint (prettier, eslint, vue-tsc) was not run per commit; the Vue files change in one commit only and are identical to the previous head's.
