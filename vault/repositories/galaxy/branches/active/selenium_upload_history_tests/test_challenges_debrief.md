Run via Claude Fable 5.2.

# Test challenges debrief

Second hardening round, on the expanded branch. The branch adds eleven E2E tests and no unit, API or plain integration tests, so most of the challenge list doesn't apply. I made one change: the three archive tests now read the history's `archived` flag through `dataset_populator.get_history` instead of a hand-built `api_get` URL. All eleven tests pass under Playwright on the new head, `24c1e6766a5`. The two tests that had no broken-behavior check now have one, and both fail when the behavior is broken.

Not acted on:
- **`test_upload_without_auto_decompress` asserts `extension != "bed"`, not a positive value.** The stored size equal to the gzipped file's size is the strong assertion. The matching API test pins `binary` under an `UNSTABLE_FLAG` note that this may become `bed.gz`, so the E2E test is better off not pinning it.
- **Archive test setup partly stays in the UI.** The histories are created and named through the history panel because the tests need the panel on a known history; archiving itself goes through the API in the two tests where it isn't the subject.
- **`test_inactive_user_cannot_upload` matches the server's error text.** The message is the behavior under test and there is no error code in the DOM to match on.
- **Selenium backend not run.** The host has no chromedriver, so the newline-joined `send_keys` path of `set_file_input` for several files is still unverified locally.

No product bug found. Nothing was pushed.

## Details

### Commits

Diff base `bdcf3575aba`. The first nine commits are unchanged. The archive commit and the seven after it have new SHAs from the autosquash; only the three archive commits changed in content, by one line each.

| Before | After | Test |
|---|---|---|
| `a5df24e3141` | `a0660129f4b` | `test_archive_current_history` (changed) |
| `308b1286464` | `f726f367ee3` | `test_paste_content_without_posix_lines` |
| `905ea221e1b` | `f6d628b9e72` | `test_upload_without_auto_decompress` |
| `1a31cf8aa2d` | `a3e6a2c372d` | `test_paste_links_spaces_to_tabs` |
| `14c994acb54` | `4e808284523` | `test_paste_links_toggle_all_deferred` |
| `ed89223df88` | `e74a738bec3` | `test_upload_from_remote_file_source_with_metadata` |
| `282226bbce3` | `43398ae80b2` | `test_unarchive_history` (changed) |
| `4818339b551` | `24c1e6766a5` | `test_archived_history_set_as_current_shows_notice` (changed) |

The change, three times in `lib/galaxy_test/selenium/test_history_archive.py`:

```python
-self.api_get(f"histories/{history_id}")["archived"]
+self.dataset_populator.get_history(history_id)["archived"]
```

The same URL was built by hand in three tests, and the populator already has a helper for it that also checks the response status.

### Per-test challenge

**`test_inactive_user_cannot_upload`.** Checks the error shown in the upload progress view and, over the API, that the history is still empty. Broken-behavior check: with `check_user_activation` in `lib/galaxy/managers/context.py` temporarily made a no-op, the test failed waiting for `.upload-progress-view .error-message`. My first attempt at this edit hit the wrong line and changed nothing, so that run passed; the result here is from the repeat, with the diff confirmed before the run. Reverted.

**`test_upload_files_from_one_selection`.** Waits for hids 1 and 2 and compares the sorted name and extension pairs. Broken-behavior check: with `addFiles` in `LocalFileUpload.vue` temporarily keeping only the first file of a selection, the test failed inside its `start_and_wait_for_uploaded_hids() == [1, 2]` assertion ("to have hid 2 - have hids [1]"). Reverted.

**`test_paste_content_spaces_to_tabs`, `test_paste_content_without_posix_lines`, `test_paste_links_spaces_to_tabs`.** Each asserts stored content over the API, the right layer for the result. The links test compares a converted and an unconverted dataset by name, so a checkbox that applied to every row, or to none, fails.

**`test_paste_links_toggle_all_deferred`.** Checks both row checkboxes after the header click, then both dataset states in the panel and over the API.

**`test_upload_without_auto_decompress`.** See "Not acted on".

**`test_upload_from_remote_file_source_with_metadata`.** One assertion on name, extension and genome build, one on content. The builds file written in `handle_galaxy_config_kwds` is needed for a dbkey other than `?`.

**`test_archive_current_history`, `test_unarchive_history`, `test_archived_history_set_as_current_shows_notice`.** They find cards by history id, not name. The "absent under My Histories" check isn't vacuous: `navigate_to_histories_page` waits for a card first and the user still has another history. The waits are `_wait_on` or SmartTarget waits; no test on the branch sleeps.

### Other items on the challenge list

- **Baseline rule.** The branch changes no product behavior, so every test pins down existing behavior and there is nothing for them to fail against. The branch has no "Baseline tests" commit and doesn't need one.
- **Unit tests.** None added. The existing `UploadTableOptionsCell.test.ts` finds its checkbox by `deferred-toggle`, which is unchanged. A unit test for the test-id map would only test the implementation.
- **`doc/source/dev/writing_tests.md` and the vault E2E notes.** The tests use `@selenium_test`, `@managed_history` where their class does, `navigation.yml` targets through `self.components`, and reusable steps in `NavigatesGalaxy` and the upload helpers. The new selectors are ids, test ids or `data-description`; none uses position or text.

### Scope candidates

None new. The upload options and archive flows the earlier evaluation listed are covered now.

### Test runs

Playwright, headless, one process at a time, on head `24c1e6766a5`.

- Regular servers: `test_upload_simplest` (warm-up), the two new `test_uploads.py` tests, the four new `test_upload_activity.py` tests and the three `test_history_archive.py` tests: 10 passed.
- Integration, own Galaxy on :8190 behind Vite on :5280: `test_user_activation.py` (2) and `test_upload_activity_remote_files.py` (4): 6 passed.
- `ruff` and `black --check` pass on the changed file.

The working tree is clean and the regular servers (Galaxy :8090, Vite :5180) are back up.
