Run via Claude Fable 5.2.

Screenshots successfully obtained.

Fifteen screenshots, recorded under Playwright (headless, 1280x1000). Thirteen come from the branch's twelve new tests (`test_paste_links_spaces_to_tabs` takes none). Two come from existing data library tests that call the screenshot helper the branch moved and changed. Two tests changed to get a good screenshot, both in `test_history_archive.py`: one now waits for the history panel to show the new name before opening the archive wizard, the other waits for the "History Restored" toast to settle. The branch's client changes are test hooks only, so no other existing test's screenshot changes.

I did not act on the staged upload table being scrolled sideways in seven of the upload screenshots; see the notes.

## Screenshots

Upload panel, staged and ready to start (taken by `upload_screenshot_when_startable`):

- `upload_activity_paste_content_advanced_options.png`: `test_upload_activity.py::test_paste_content_without_posix_lines`. Paste File Content in Advanced mode, one dataset, with POSIX unchecked and Auto-decompress checked. Table scrolled right.
- `upload_activity_paste_content_spaces_to_tabs.png`: `test_upload_activity.py::test_paste_content_spaces_to_tabs`. Paste File Content, type "tabular", Spaces→Tabs checked on the row and in the header. Table scrolled right.
- `upload_activity_paste_links_all_deferred.png`: `test_upload_activity.py::test_paste_links_toggle_all_deferred`. Paste Links/URLs with two URLs, Deferred checked in the header and on both rows. Table scrolled right.
- `upload_local_files_one_selection_staged.png`: `test_uploads.py::test_upload_files_from_one_selection`. Upload from Computer with "2 file(s) selected", `1.bed` and `1.fasta` with their sizes. Not scrolled: Name, Size and Type show, the columns to the right are cut off.
- `upload_local_file_auto_decompress_off.png`: `test_uploads.py::test_upload_without_auto_decompress`. Upload from Computer in Advanced mode, one file, POSIX checked and Auto-decompress unchecked. Table scrolled right.
- `upload_remote_files_metadata_staged.png`: `test_upload_activity_remote_files.py::test_upload_from_remote_file_source_with_metadata`. Choose Remote Files, one file, reference "Honeybee (Apis mellifera): apiMel3", Spaces→Tabs checked. Table scrolled right, so the new name and the type are out of view.
- `upload_remote_files_deferred_staged.png`: `test_upload_activity_remote_files.py::test_upload_from_remote_file_source_deferred`. Choose Remote Files, one file, Deferred checked. Table scrolled right.
- `upload_activity_data_library_staged.png`: `test_upload_activity.py::TestUploadActivityDataLibrary::test_upload_from_data_library` (existing test, shared helper). Import from Data Library with `1.bed` staged.
- `upload_activity_data_library_target_history_staged.png`: `TestUploadActivityDataLibrary::test_upload_list_from_data_library_to_target_history` (existing test, shared helper). Two datasets staged, target history "library list target (not current)" and the "current history changed" warning.

History archiving (`test_history_archive.py`):

- `history_archive_wizard.png`: `test_archive_current_history`. The Archive page for the current history, with its name in the heading and the history panel, the explanation and the "Archive history" button.
- `history_archive_archived.png`: same test. The green "This history has been archived" alert, and the history panel with the orange "History has been archived" notice.
- `histories_archived_list.png`: same test. Histories > Archived Histories with the archived history's card: Unarchive, View and Set as Current. The history panel has moved to a new "Unnamed history".
- `histories_archived_list_after_unarchive.png`: `test_unarchive_history`. Archived Histories showing "No histories found", and the "History Restored" toast naming the history.
- `history_panel_archived_notice.png`: `test_archived_history_set_as_current_shows_notice`. The archived history's card with a disabled "Current" button, and the history panel on that history with the "History has been archived" notice.

User activation:

- `user_activation_inactive_upload.png`: `test_user_activation.py::test_inactive_user_cannot_upload`. The "account has not been activated" banner, and Upload Progress with "Pasted Dataset 1" failed: "Action requires account activation." The history is empty.

## Notes

- **The staged upload table is scrolled sideways in seven screenshots.** The table is wider than the panel at this viewport, and clicking a checkbox in the Upload Settings column scrolls it right. The checkboxes each test is about are in view, but the Name column and part of Type are not. In the two paste-content screenshots the text area looks empty for the same reason: the pasted text is at its left edge. I left it. No scroll position shows both ends, and the scrolled view is what a user sees after ticking an option. `upload_remote_files_metadata_staged` loses the most, since that test also sets the name and type.
- **In Advanced mode the row's delete icon touches the "Auto-decompress" label**, and the header's label is clipped to "Auto-decompre". Visible in `upload_activity_paste_content_advanced_options` and `upload_local_file_auto_decompress_off`. This is product layout at this panel width, not something the branch changed.
- **`history_archive_archived` is a moment in transition.** The history panel is reloading ("Loading History...", spinners in its header) just before Galaxy moves the user to another history, and the heading still says "current". The alert and the panel notice are what the screenshot is for, and both show.
- **The toast in `histories_archived_list_after_unarchive` covers the pagination buttons.** That is where toasts rest.
- **The failed upload in `user_activation_inactive_upload` shows "100%"** next to its error, while the summary above says "0/1 files, 1 error". A product detail, not changed here.
- **The first recording of `history_archive_wizard` showed "Unnamed history"** in the panel and the wizard's heading, although the test had already renamed the history and the server had the new name. The client showed the name a moment later (the next screenshot in the same run had it). This is a short lag on a loaded host, not a lost rename; the test change below waits it out.
- The first recording of `histories_archived_list` caught a spinner in the card's size badge. Later recordings, including the final one, show "0 bytes". I did not add a wait for it.

## Test changes

Both in `lib/galaxy_test/selenium/test_history_archive.py`, each squashed into the commit that introduced its test.

`test_archive_current_history`, in "Test archiving the current history from History options" (now `9d01ae5917c`, was `4572a0b1e95`):

```python
# the server has the new name a moment before the panel and the wizard's heading show it
self._wait_on(
    lambda: self.history_panel_name() == name,
    "history panel to show the new history name",
    wait_type=self.wait_types.UX_TRANSITION,
)
self.history_panel_archive(screenshot_name="history_archive_wizard")
```

`test_unarchive_history`, in "Test unarchiving a history from Archived Histories" (now `6fffacea3c0`, was `c690f32f1cf`):

```python
self.histories_unarchive(history_id)
# let the confirmation toast finish sliding in so the screenshot doesn't catch it half off the page
self.components.toast.message.wait_for_visible()
self.sleep_for(self.wait_types.UX_RENDER)
self.screenshot("histories_archived_list_after_unarchive")
```

The autosquash had no conflicts. The branch is still 20 commits on `bdcf3575aba`, head `34860e93198` (was `9ae53f378dd`). The tree differs from `9ae53f378dd` only by these nine added lines in `test_history_archive.py`. The branch's client files were touched after the rebase. `ruff` and `black --check` pass on the file. Nothing was pushed, so the pushed head is still `9ae53f378dd`.

## Runs

All Playwright, headless, one process at a time.

| Run | Head | Result |
|---|---|---|
| Framework: `test_paste_content` (warm-up), the four new `test_upload_activity.py` tests, the two new `test_uploads.py` tests, the three `test_history_archive.py` tests, and the two data library tests | `9ae53f378dd` | 12 passed in 329s |
| Integration (own Galaxy on :8190, Vite :5280): `test_upload_from_remote_file_source` (warm-up), `..._with_metadata`, `..._deferred`, and `test_inactive_user_cannot_upload` | `9ae53f378dd` | 4 passed in 173s |
| `test_history_archive.py`, three tests, with the two waits in the working tree | `9ae53f378dd` plus the change | 3 passed in 68s |
| `test_history_archive.py`, three tests, after the autosquash | `34860e93198` | 3 passed in 55s |

- The five archive screenshots are from the last run, on the final head. The other ten are from the first two runs on `9ae53f378dd`; the final head differs from it only in `test_history_archive.py`, so they were not recorded again.
- No run needed a retry, and no first test hit the `Page.goto` timeout.
- `GALAXY_TEST_SCREENSHOTS_DIRECTORY` reaches pytest through `int_run.sh` when exported by the caller.
