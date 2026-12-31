Run via Claude Fable 5.2.

**Recommendation: expand.** The four extracted tests are sound, but the branch leaves most of what its own refactors opened up untested: two of the four row options it now gives test ids to, row metadata on remote-file rows (which the helper accepts and cannot apply), the header "toggle all" checkboxes, and everything about archiving after the Archive click. I recommend one re-scope that adds seven tests, one assertion and three small test-infrastructure commits, all inside the upload panel and history archiving, with no product change beyond test ids. Two reviewer candidates are rejected: scoping the inline workflow upload context (it belongs with the workflow tests group) and a second deferred-row test (dev already has one; it only needs the host launcher fixed to run).

# Scope evaluation: selenium_upload_history_tests

## Recommended additions

The coordinator can implement this list as is. Order within each area matters only where noted.

Test infrastructure (refactor commits, placed with the existing three ahead of the tests):

1. **Row test ids on remote-file rows.** Add `upload-row-${index + 1}-name`, `-extension`, `-dbkey`, `-options` and `-remove` to the staged-files table in `RemoteFilesUpload.vue`, as the other three method views have. No helper change is needed; `UploadItem`'s setters and `remove()` then work on remote rows.
2. **Header option test ids and a toggle-all helper.** Give `UploadTableOptionsHeader.vue`'s checkboxes `data-test-id="<option>-toggle-all"` from the same key map as the row cell, add `upload_activity.header_option_checkbox` / `header_option_label` targets, and a `toggle_all_option(option: UploadRowOption)` on the staging context (exposed on the mode contexts).
3. **One helper for opening the Histories activity.** `navigate_to_histories_activity()` (`home()` plus the activity click), used by `navigate_to_histories_page`, `navigate_to_histories_shared_with_me_page`, `navigate_to_published_histories` and this branch's `navigate_to_archived_histories`.

Tests, one per commit:

4. **`test_upload_activity.py::test_paste_content_without_posix_lines`.** Advanced mode on, paste `a` with `{"extension": "txt", "to_posix_lines": False}`, expect content `a` with no trailing newline. Adds `to_posix_lines` to `UploadMetadata` and a one-line `set_to_posix_lines`.
5. **`test_uploads.py::test_upload_without_auto_decompress`.** Advanced mode on, local file `4.bed.gz` with `{"auto_decompress": False}`; expect the dataset to stay compressed (API `file_size` equals the file's size on disk and the extension is not `bed`). Adds `auto_decompress` to `UploadMetadata` and `set_auto_decompress`. With this, every `UploadRowOption` has a setter and a test.
6. **`test_upload_activity.py::test_paste_links_spaces_to_tabs`.** Two `base64://` links with space-separated content through `stage_paste_links`, `space_to_tab` on the first only; the first dataset has tabs and the second keeps its spaces. This is the caller for `apply_metadata` through `stage_paste_links` and checks that a row option lands on the right row of several.
7. **`test_upload_activity.py::test_paste_links_toggle_all_deferred`.** Stage two links, toggle all Deferred from the header, check both rows read as checked, start, and both hids reach `deferred`. Needs item 2.
8. **`test/integration_selenium/test_upload_activity_remote_files.py::test_upload_from_remote_file_source_with_metadata`.** Write a space-separated file into the Posix source, stage it with `{"name": ..., "extension": "tabular", "dbkey": "apiMel3", "space_to_tab": True}`, and check name, extension, dbkey and tab-separated content. Needs item 1.
9. **Archive test also checks the switch.** In `test_archive_current_history`, assert the current history is no longer the archived one after archiving (fixup into the existing commit).
10. **`test_history_archive.py::test_unarchive_history`.** Archive through the API (`dataset_populator.archive_history`), open Archived Histories, click the card's Unarchive (`#g-card-action-restore-history-${history_id}`), confirm in `confirm_dialog`, then: the card leaves the archived list, the API shows `archived` false, and the card is back under My Histories. Adds `histories.history_card.unarchive` and a `histories_unarchive(history_id)` helper.
11. **`test_history_archive.py::test_archived_history_set_as_current_shows_notice`.** From Archived Histories, click the card's Set as Current (`#g-card-action-switch-history-${history_id}`); the history panel shows the "History has been archived" alert. Adds `data-description="history archived message"` to that `GAlert` in `HistoryMessages.vue`, next to the existing `over quota message`.

Items 5 and 11 depend on product behavior I read from the code and API tests but could not run here. If either behaves differently, drop that test and report the behavior in the debrief; the rest of the re-scope stands without it.

One thing to run, not write: `test_upload_activity.py::test_multiple_paste_links` (see candidate 6 below).

## Possible Decompositions

As implemented the branch is 168 added and 68 removed lines over 11 files in seven commits: three refactors (67 added, 65 removed, 6 files) and four tests. This is how it could split; no split is recommended here.

**Option A: one PR.** All seven commits in the current order.

**Option B: refactors, then tests.** PR 1 is the three refactor commits (`apply_metadata`, row option test ids, the `local_file_input` target). PR 2 is the four tests on top. PR 2 depends on PR 1 only through the Spaces→Tabs test, which uses the row option targets.

**Option C: by area, two PRs.** Upload (the three refactors plus the inactive-user, Spaces→Tabs and several-files tests) and history archiving (the archive test with its selectors and two helpers). The two share no code and can land in either order. After the recommended re-scope this is the more natural cut: about ten upload commits and four archive commits.

**Option D: by test suite.** The integration test (`test_user_activation.py`, plus the remote-files test if added) apart from the framework tests. Either lands first; the remote-files test needs the row option refactor.

Ordering inside any PR: the row option refactor ahead of the Spaces→Tabs test; the header test ids ahead of the toggle-all test; the remote-file row ids ahead of its test; the Histories activity helper ahead of the archive commit.

## Scopes considered

### As implemented

Four extracted tests (inactive user's upload, Spaces→Tabs paste, several local files in one selection, archive the current history) on three refactors of the upload helpers and selectors.

| Pros | Cons |
|---|---|
| <ul><li>Matches the extraction exactly; all four pass under Playwright.</li><li>Small and easy to review.</li></ul> | <ul><li>Adds a `to-posix-lines-toggle` test id, a generic `_set_option` and `space_to_tab` on pasted links with no caller.</li><li>`stage_remote_file(..., metadata)` still times out on any metadata key.</li><li>Archiving is tested only up to the archived list; nothing restores a history or looks at what the user sees next.</li></ul> |

### Recommended: upload options and archive follow-through

The eleven items above: every row option gets a setter and a test, remote-file rows take metadata, the header toggles get a test, and archiving is followed to the switch, the notice and Unarchive.

| Pros | Cons |
|---|---|
| <ul><li>Every helper and test id the branch adds gets a caller.</li><li>Fixes a real gap in the helpers (remote-row metadata) with five attributes in one Vue file.</li><li>Archive coverage matches the user path in the GTN FAQ, and Unarchive has no E2E test today.</li><li>Stays in the two areas of this group; takes nothing from the workflow, interactive tool, tool form or Activity Bar groups.</li></ul> | <ul><li>Roughly doubles the branch (seven new tests, about 200 to 250 more lines).</li><li>One more integration test, which needs its own Galaxy on this host.</li><li>Three more Vue files touched, attributes only.</li></ul> |

### Larger: also the inline workflow upload context and the free-storage archive path

Adds scoping of every staging selector in `UploadMethodInlineContext` and a test of archiving with an export record and purge.

| Pros | Cons |
|---|---|
| <ul><li>Closes the P1 Codex raised.</li><li>Covers the second tab of the archive wizard.</li></ul> | <ul><li>The inline context is the workflow run form, which is the standing branch's next group.</li><li>It is a redesign of that context, not a selector fix: the paste textarea and every row target are page-wide too.</li><li>The export path needs a configured file source and task-based export; it is an integration test of its own size.</li></ul> |

## Details

<details>
<summary>Each reviewer candidate</summary>

**1. POSIX line-ending test. Recommend (item 4).** Real and small. The POSIX and Auto-decompress options only render in advanced mode (`localUploadOptionVisibility`), so the test has to call `activate_advanced_mode()`, which exists and is exposed on the mode contexts; one integration test already uses `set_advanced_mode`. The API side is pinned by `test_tools_upload.py::test_post_lines_trailing_off`. The UI default is covered by `test_paste_content_converts_to_posix_lines_by_default`; nothing covers turning it off. I added Auto-decompress (item 5) for the same reason: its test id predates the branch and has no caller. `test_tools_upload.py::test_upload_auto_decompress_off` asserts `binary` for `4.bed.gz` and marks that unstable, so the UI test should assert that the file stayed compressed instead of the exact extension.

**2. Remote-file row ids. Recommend (items 1 and 8).** Confirmed in `RemoteFilesUpload.vue`: the staged table renders `UploadTableNameCell`, `UploadTableExtensionCell`, `UploadTableDbKeyCell`, `UploadTableOptionsCell` and a remove button with no test ids, and its slots don't take `index`. `stage_remote_file` and `stage_remote_files` both accept metadata and pass it to setters that cannot find a row. No existing test passes metadata to them (`test_upload_activity_remote_files.py`, `test_upload_ftp.py`, `test_upload_file_sources.py` all stage without it), which is why this has gone unnoticed. Remote rows use `urlUploadOptionVisibility`, so Spaces→Tabs and Deferred are offered. I left Deferred out of the proposed test because a deferred dataset from a `gxfiles://` Posix source is a separate behavior.

**3. Inline workflow upload scoping. Reject.** Confirmed that `#local-file-input` is page-wide and that `UploadMethodInlineContext` scopes only the method buttons and Start/Cancel. But the paste textarea (`.paste-textarea`) and all `upload-row-N-*` targets are unscoped in the same way, so this is not one lookup to fix. The only inline tests are in `test_workflow_run.py`, and the workflow tests are the standing branch's next group. Hand it to that group as a finding.

**4. Histories activity helper. Recommend (item 3).** Three helpers on dev repeat `home()` plus the activity click and the branch adds a fourth; the unarchive and notice tests go through it again. It is a four-line helper and four one-line call sites.

**5. More archive coverage. Recommend (items 9, 10, 11).** `historyStore.archiveHistoryById` switches to the next available history or creates one, which is the FAQ's "Galaxy switches you to another history"; one assertion covers it. Unarchive is a primary action on archived cards with a confirm dialog (`useHistoryCardActions.onRestoreHistory`) and has no E2E test; `test_history_storage.py` only archives through the API to test purge. The panel notice (`HistoryMessages.vue`) has no id, so item 11 adds a `data-description`. Not recommended: the "Free storage space" tab (export record and purge), for the reasons in the larger scope.

**6. `space_to_tab` on pasted links, and deferred on one of several rows. Recommend the first (item 6), reject the second.** Paste-links rows do offer Spaces→Tabs, and `stage_paste_links` is the one path into `apply_metadata` that no test gives an option other than `deferred`. Deferred on one row of several is already what `test_multiple_paste_links` does on dev. Its failure here is the host launcher, not a bug on dev: `test-data/2.txt` is not in the Galaxy tree and never was; it lives in `galaxy-test-data`, which the default `GALAXY_TEST_FILE_DIR` (`test-data,https://github.com/galaxyproject/galaxy-test-data.git`) falls back to. `e2e.sh run` exports `GALAXY_TEST_FILE_DIR=$WT/test-data` alone. Run that test once with the default value, or with `GALAXY_TEST_DATA_REPO_CACHE` pointed at a clone another worktree already has (several have `test-data-cache/ad1daf4e1504da1acd42c088c6f49be6/2.txt`), since the refactor changed the deferred selectors it uses.

**7. Header "toggle all". Recommend (items 2 and 7).** The header checkboxes have no test ids and are selected by nothing. The bulk toggle logic (`bulkUploadOperations.ts`, `uploadOptionBindings.ts`) has no vitest either, so an E2E test is its only coverage. Deferred on paste-links is the best subject because `PasteLinksContext._staged_dataset_states` already reads the state back from the rows.

**8. Refactor commits as their own PR. Not a scope change.** Listed as Option B above.

</details>

<details>
<summary>"Collection upload counts" from the standing branch</summary>

Already upstream; not a candidate. The standing branch's `162dfdb49b4` ("a collection upload counts as one hid") went into #25559 as its collection-upload-hids expansion. On dev at `bdcf3575aba`, `test_uploads.py::test_upload_pair` and `test_upload_activity.py::test_deferred_list_upload` assert `start_and_wait_for_uploaded_hids() == [1]`, and `git log origin/dev..jmchilton/galaxy_ui_driver` no longer has that commit. The only commits left on the standing branch in this group are the four this branch extracted.

</details>

<details>
<summary>Product observations (not to fix here)</summary>

- `useHistoryCardActions.ts` gives two primary actions the id `restore`: Restore (for a deleted history) and Unarchive (in the archived view). A history that is deleted but not purged and shown in the archived view would render two buttons with the same DOM id, `g-card-action-restore-history-<id>`. Read from the code, not reproduced.
- The inline workflow upload panels each render `id="local-file-input"`, so the id is duplicated when several are mounted (from the Codex review).

</details>
