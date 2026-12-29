Run via Claude Opus 5.6 at high effort.

- [x] What does the user see when it fails? Nothing changes for users; a developer sees the selector that timed out, or the actual and expected values.
  <details>

  - **Missing or stuck element**: `Timeout waiting on CSS selector [#dataset-attributes-convert] to become clickable.` The selectors come from `navigation.yml`, so the message leads back to the client markup.
  - **Wrong Datasets list**: `_assert_rows` compares whole rows (name, history, extension), so pytest shows the difference between the two lists.
  - **Failed attribute edit**: `_assert_success_alert` includes the alert's text in the failure. Before, it only said the alert wasn't a success.
  - **Failed error report**: the assertion includes the message the form showed.
  - **Least informative**: the deleted checks in `test_datasets_list_delete_selected`, which only report a boolean and the dataset passed in.

  When `GALAXY_TEST_ERRORS_DIRECTORY` is set, the framework also saves a stack trace, a last screenshot and the DOM.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. The branch adds browser tests, and they check what the user sees and, for changes to data, the result over the API or in the email sent.
  <details>

  | Test | Checked beyond the click |
  |---|---|
  | Report an error | Recipients and subject of the email, plus the message and stderr in its body |
  | Change datatype | Extension over the API, and the type shown after reopening the form |
  | Convert datatype | Extension and converted content of the new dataset |
  | Datasets list: delete | The selected dataset is deleted, the other one isn't |
  | Datasets list: copy | The copy's name and content in the target history, and the source history still has two datasets |
  | Datasets list: history link | The current history changes, and the panel shows only that dataset |
  | Datasets list: search | Rows across two histories in order, one match, then no match |
  | Show Related Items | The unrelated dataset comes back and the filter text is empty |
  | Tool stdout and stderr | Exact text of each stream, which differ |

  Closest to restating the implementation is the Copy Link test. It compares the copied URL with the expected download URL and the Download button's link, but doesn't download from it.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? N/A, the whole branch tests existing behavior.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
