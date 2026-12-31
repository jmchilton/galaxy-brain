Run via gpt-6.2-sol at high effort.

# Codex review

Codex reviewed the expanded branch at `6b8bef26025` and reported four findings. Two are fixed and two are left, both existing designs of the upload helpers.

Codex's sandbox failed to start again, so it read the pushed branch on GitHub, which matched the local head.

Acted on, both fixed by the subagent that ran the [quality review](thermo_nuclear_review.md):
- **Deferred remote files in `start_and_wait_for_uploaded_hids`.** Remote-file rows offer Deferred, and the generalized option helpers can now set it, but `RemoteFilesContext` expected every dataset to end `ok`. A new `UrlUploadContext` holds the read-the-rows `_staged_dataset_states` that `PasteLinksContext` had, and both inherit it. A temporary test that deferred a remote file returned `[1]` in state `deferred`.
- **Clicking a disabled datatype select.** All four staged tables disable the row's extension and dbkey selects until their configuration loads. `row_extension_select` and `row_dbkey_select` now match only an enabled select, as `composite_type_enabled_dropdown` does, and `set_extension` and `set_dbkey` share `_set_select`. This is its own leading commit.

Not acted on:
- **Inline workflow uploads and page-wide option selectors.** `UploadMethodInlineContext` uses page-wide targets for the paste box and every row control, not only the new option helpers. Scoping it is a redesign that belongs with the workflow tests group; no test here uses the inline context.
- **Row handles after a re-sort.** `stage_local_files` numbers its items by staging order, like every other staging helper, so a table sorted before more files are added would hand back handles for the wrong rows. That is how these helpers index rows today.

## Details

1. **P1, `upload_activity_helpers.py`: deferred remote uploads time out in the completion helper.** Stage a file from Posix, `toggle_all_option("deferred")`, then `start_and_wait_for_uploaded_hids()`: the dataset reaches `deferred` and the helper waits for `ok`.
2. **P2, `upload_activity_helpers.py`: inline upload option helpers can modify another workflow input.** With the upload tabs of two workflow inputs open, `upload_inline("paste-content", label="second").toggle_all_option("space-to-tab")` clicks the first input's header checkbox.
3. **P2, `upload_activity_helpers.py`: multi-file staging returns handles for the wrong rows after sorting.** Stage `1.fasta`, sort by name, then stage `2.tabular` and `1.bed` in one selection; the first returned handle addresses `1.fasta`.
4. **P2 (likely), `test_upload_activity_remote_files.py`: the remote metadata test can click the datatype selector before it is enabled**, when datatypes and the file listing load before the genome options.

Coverage note from Codex: all 18 changed files reviewed statically; no servers, browsers, builds or tests run.
