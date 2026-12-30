Run via Claude Opus 5.6 at high effort.

- [x] What does the user see when it fails? A developer sees which wait timed out or the value that was wrong, for example "deferred option of upload row 2 to be checked".
  <details>
  <summary>Evidence</summary>

  - `_toggle_checkbox` in `upload_activity_helpers.py` names the option, the row or table header, and the state it waited for.
  - An option the upload method doesn't offer times out on its navigation target, such as `upload_activity.row_option_checkbox`.
  - `stage_local_files([])` fails with "stage_local_files needs at least one file to select".
  - The polling waits in `test_archive_current_history` each say what they waited for, such as "current history to switch away from the archived history".
  - Most dataset assertions compare whole values or print the dataset. `test_inactive_user_cannot_upload` prints the error text it found.
  - The three `["archived"]` assertions in `test_history_archive.py` have no message, so those failures show only the source line and a boolean.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the twelve E2E tests drive the UI and check what the user ends up with: dataset content, state and metadata, the error shown, or where the history is listed.
  <details>
  <summary>Evidence</summary>

  | Test | Outcome checked |
  |---|---|
  | `test_inactive_user_cannot_upload` | Activation error is shown and the history stays empty |
  | `test_paste_content_spaces_to_tabs` | Tab-separated content, three columns |
  | `test_paste_content_without_posix_lines` | Content is `a`, with no newline added |
  | `test_paste_links_spaces_to_tabs` | Only the chosen link's content is converted |
  | `test_paste_links_toggle_all_deferred` | Both row checkboxes are checked and both datasets end deferred |
  | `test_upload_files_from_one_selection` | Two datasets with the right names and datatypes |
  | `test_upload_without_auto_decompress` | Stored at the compressed file's size, and not as `bed` |
  | `test_upload_from_remote_file_source_with_metadata` | Name, datatype, genome build and converted content |
  | `test_upload_from_remote_file_source_deferred` | Deferred state and the source URI of the chosen file |
  | `test_archive_current_history` | Another history becomes current, and the archived one is listed only under Archived Histories |
  | `test_unarchive_history` | The history leaves Archived Histories and is back in My Histories |
  | `test_archived_history_set_as_current_shows_notice` | The archived notice appears and the history is still archived |

  Some outcomes are read through the API after the UI action.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? N/A for baseline tests; the eight refactor and test id commits all come before the first new test.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
