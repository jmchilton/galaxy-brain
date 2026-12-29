Run via gpt-6.2-sol at high effort.

# Codex review

Codex reported four findings. I fixed two and left two, which are limits of the base's upload helpers that this branch inherits; both go to the scope evaluation.

Codex's sandbox failed to start, so it read the pushed head `cbc4f1de7ed` from GitHub, which predates the test challenge and E2E polish. I checked each finding against the local head.

Acted on:
- **Archived Histories navigation with no active history.** `navigate_to_archived_histories` went through `navigate_to_histories_page`, which waits for a history card, so it would time out for a user whose My Histories list is empty. It now opens the Histories activity and clicks the tab.
- **Multi-file test and duplicates.** The name→extension dict would hide a duplicate dataset. The test compares a sorted list of `(name, extension)` pairs.

Not acted on:
- **Row options on remote-file rows.** `RemoteFilesUpload.vue` has none of the `upload-row-N-*` hooks, so `stage_remote_file(..., {"space_to_tab": True})` times out. Name, extension and dbkey metadata already fail the same way on the base. Confirmed; it needs the id family added to that component, which is a scope question.
- **Inline workflow uploads share `#local-file-input`.** `stage_local_files` uses the same page-wide picker lookup as the base's `stage_local_file`, so with two inline upload panels mounted it could stage into the first. Confirmed as inherited from the base; no test here uses the inline context.

Both affected tests pass under Playwright after the fixes.

## Details

1. **P1, `navigation.yml`: the Spaces→Tabs selector cannot find remote-file rows.** The selector needs `upload-row-${row}-name`; `RemoteFilesUpload.vue` renders the same option cell without that hook, and `stage_remote_file()` passes `UploadMetadata` through to `set_space_to_tab()`. The selector has since changed to `upload-row-${row}-options`, which that component also lacks.
2. **P1, `upload_activity_helpers.py`: multi-file staging can attach files to the wrong workflow input.** `stage_local_files()` is inherited by `UploadMethodInlineContext` and looks the picker up page-wide. Inline workflow fields keep their panels mounted with `v-show`, each with `id="local-file-input"`.
3. **P2, `navigates_galaxy.py`: Archived Histories navigation times out when My Histories is empty.**
4. **P2, `test_uploads.py`: the multi-file test passes when a selection creates duplicate datasets.**

Coverage note from Codex: all eight changed files of `cbc4f1de7ed` reviewed, with surrounding client and server code; no servers, browsers, builds or tests run.
