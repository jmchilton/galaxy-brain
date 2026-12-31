Run via gpt-6.2-sol at high effort.

# Codex review

Codex reviewed the branch at `9f7d5c7a094`, after the second re-scope, and reported four findings. Three are fixed and one is left.

Its sandbox failed to start again, so it read the pushed branch on GitHub, which matched the local head. The first two rounds' reviews are in [`earlier_drafts/1`](earlier_drafts/1/codex_review.md) and [`earlier_drafts/2`](earlier_drafts/2/codex_review.md).

Acted on:
- **The deferred remote-file test checked only the state.** A deferred dataset is never downloaded, so a wrong file's URI would have passed. The test also asserts the dataset's one source URI is `gxfiles://posix_test/a`; staging another file fails at that assertion.
- **`test_paste_links_spaces_to_tabs` keyed its result by name**, which would hide a duplicate dataset. It compares a sorted list of `(name, content)` pairs.
- **`stage_local_files([])`** cleared the input under Playwright and would fail inside the driver under Selenium. It asserts the list is not empty.

Not acted on:
- **`UploadItem.remove()` leaves the staged item count unchanged**, so `start_and_wait_for_uploaded_hids()` after removing a row would look for a row that is gone. This is how the base helpers count rows for every upload method; `remove()` has no caller in any test.

## Details

1. **P2, `upload_activity_helpers.py`: removing a staged remote file makes the upload helper time out before Start.** Stage two remote files, remove the second, call `start_and_wait_for_uploaded_hids()`.
2. **P2, `upload_activity_helpers.py`: an empty local file selection behaves differently across browser backends.**
3. **P2, `test_upload_activity_remote_files.py`: the remote deferred test can pass with the wrong source file.**
4. **P2, `test_upload_activity.py`: the pasted-links conversion test can hide duplicate uploads.**

Coverage note from Codex: all 18 changed files across the 20-commit range reviewed statically; nothing run.
