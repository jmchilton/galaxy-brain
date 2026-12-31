# Implementation review

The review found no blocking problems and five low-severity points. I acted on all five, though two differently from the suggestion.

Acted on:
- `stage_local_files` lost its unused `metadata_list` parameter and returns the staged items, like `stage_remote_files`.
- `_create_item` and `stage_paste_links` share a new `_apply_metadata`, so pasted links take `space_to_tab` too.
- `archived_tab_active` is one selector, `#histories-archived-tab .nav-link.active`; bootstrap-vue puts the id on the `li` and `active` on the link.
- `history_panel_archive` and `navigate_to_archived_histories` return `-> None`.
- `histories.archive._` is gone instead of being used as a `${_}` prefix. An unparameterized sub-component raises `KeyError: '_'` on `${_}`, so `archive_button` spells out `.history-archive-wizard .archive-history-btn`.

Not acted on: nothing.

The reviewer lost Bash to a full `/tmp` quota midway and finished by reading files. It did not compare against the four source commits or confirm the server's error wording; the local Playwright runs cover the wording.

## Details

### Findings

1. **Low: `stage_local_files` diverges from `stage_remote_files`** (`lib/galaxy/selenium/upload_activity_helpers.py`). No caller passes `metadata_list`, there is no length check, so a short list makes `_item_count` undercount and `start_for_uploaded_hids` return wrong hids; the inner method returns `self` where the sibling returns the items.
2. **Low: `space_to_tab` is dropped by `stage_paste_links`**, which has its own copy of the name/extension/dbkey/deferred block. Suggested an `_apply_metadata` shared with `_create_item`.
3. **Nit: `histories.archive` selectors are unscoped** although `_` is defined.
4. **Nit: `archived_tab_active` guesses the DOM** by covering both the `li` and the link.
5. **Nit: typing.** The two new `NavigatesGalaxy` helpers lack `-> None`.

### Checked and fine

- Activation test: `.upload-progress-view .error-message` matches `UploadProgress.vue` and `UploadFileRow.vue`; the test fails if the upload succeeds or the error isn't shown.
- Spaces→Tabs test: asserts tab-separated content and `metadata_columns == 3` over the API. `tr:has([data-test-id="upload-row-N-name"])` picks the main row; the checkbox and `+ .g-checkbox-label` mirror `set_deferred`.
- Multi-file test: both hids reach ok and the name→extension map is exactly the two files.
- Archive test: the absent check on My Histories is not vacuous, because the user's original history is still listed.
- `set_file_input` with a list: newline-joined paths in one `send_keys` is the standard WebDriver way to fill a `multiple` input, and `#local-file-input` is `multiple`.
- Nothing is Playwright-only; `:has()` is already used in `navigation.yml`.
- `UploadTableOptionsCell.test.ts` is unaffected by the test-id map.
- No gxui-only leftovers beyond findings 1 and 3.
