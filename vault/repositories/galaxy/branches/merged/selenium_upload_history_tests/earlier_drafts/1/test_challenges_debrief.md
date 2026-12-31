Run via Claude Fable 5.2.

# Test challenges debrief

The branch adds four E2E tests and no unit, API or integration tests, so most of the challenge list doesn't apply. I made one change: `test_inactive_user_cannot_upload` now also asserts that the history is still empty. The other three tests are unchanged. All five tests involved pass under Playwright on the new head, `1aeb51ab019`.

Not acted on:
- **No test for turning off POSIX line conversion.** The branch gives the "to POSIX lines" checkbox a `to-posix-lines-toggle` test id that nothing uses. A test that pastes `a` with the option off and expects no trailing newline would use it, alongside the existing `test_paste_content_converts_to_posix_lines_by_default`. It is a fifth test plus a `to_posix_lines` metadata key, so I left it as a candidate for the scope evaluation.
- **No test for `space_to_tab` on pasted links.** `_apply_metadata` now gives `stage_paste_links` that key with no caller. The paste-content test covers the same checkbox and setter, so a second test would add little.
- **Archive test setup stays in the UI.** It creates its history through the history panel, not the API, because the subject is "archive the current history" and the panel has to be on that history anyway.
- **Selenium backend not run.** The host has no chromedriver, so the newline-joined `send_keys` path of `set_file_input` for several files is unverified locally.

No product bug found.

## Details

### Commits

Diff base `961cb7cc937`. Only the first commit's content changed; the other three have new SHAs from the autosquash.

| Before | After | Test |
|---|---|---|
| `b59fbb3f8a2` | `d34f8988b4a` | `test_user_activation.py::test_inactive_user_cannot_upload` |
| `e00f24bb1c6` | `7a1f6e2598d` | `test_upload_activity.py::test_paste_content_spaces_to_tabs` |
| `acebedef47b` | `671259c1c84` | `test_uploads.py::test_upload_files_from_one_selection` |
| `cbc4f1de7ed` | `1aeb51ab019` | `test_history_archive.py::test_archive_current_history` |

The whole change against the old head `cbc4f1de7ed` is one line in `test/integration_selenium/test_user_activation.py`:

```python
assert self.history_contents() == []
```

Nothing was pushed.

### Per-test challenge

**`test_inactive_user_cannot_upload`.** The test only checked the error text in the upload progress view, which would still pass if the server reported the error and created a dataset anyway. It now also checks over the API that the history has no datasets. `history_contents()` returns `{}` when the history isn't in the user's list, so comparing to `[]` can't pass by accident.

**`test_paste_content_spaces_to_tabs`.** It asserts the stored content and `metadata_columns` over the API, which is the right layer for the result. I checked it isn't vacuous: with `"space_to_tab": False` as a temporary edit, it failed at its own assertion (`'gene start end' != 'gene\tstart\tend'`). The edit was reverted.

**`test_upload_files_from_one_selection`.** It waits for hids 1 and 2 and compares the full name-to-extension map, so a selection that staged only one file, or staged one twice, fails.

**`test_archive_current_history`.** It checks the `archived` flag over the API, then the card by history id: absent under My Histories and present with its name under Archived Histories. The absence check isn't vacuous, because `navigate_to_histories_page` waits for a history card first and the user's original history is still listed.

### Other items on the challenge list

- **Baseline rule.** The branch changes no product behavior, so all four tests pin down existing behavior and pass without the branch's other changes, given its selectors and helpers. There is nothing for them to fail against.
- **Vitest.** `UploadTableOptionsCell.test.ts` already covers the component whose test-id lookup changed, and it finds the checkbox by `deferred-toggle`, which is unchanged. No new unit test is warranted for a test-id map.
- **`doc/source/dev/writing_tests.md` and the vault E2E notes.** The tests use `@selenium_test`, `navigation.yml` components through `self.components`, SmartTarget waits, and the API for verification. The three upload tests drive the upload form through the UI because the form is the subject.

### Test runs

Playwright, headless, one process at a time.

- Regular servers, final head: `test_paste_content` (warm-up), `test_paste_content_spaces_to_tabs`, `test_upload_files_from_one_selection`, `test_archive_current_history`: 4 passed.
- Integration, own Galaxy on :8190 behind Vite on :5280, on the working tree that became the final head: `test_register_resend_and_activate` and `test_inactive_user_cannot_upload`: 2 passed.
- `ruff` and `black --check` pass on the changed file.

The regular servers (Galaxy :8090, Vite :5180) were restarted after the integration run and are up.
