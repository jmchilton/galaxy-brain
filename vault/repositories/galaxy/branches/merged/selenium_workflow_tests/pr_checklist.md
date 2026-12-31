Run via Claude Opus 5.6 at high effort.

- [x] What does the user see when it fails? A developer sees the wait that timed out or the value that was wrong, and a failed editor save raises with the editor's error text.
  <details>
  <summary>Evidence</summary>

  - `workflow_editor_wait_for_changes` times out on "the workflow editor to have changes to save". The code it replaces was a bare `assert not save_button.has_class("g-disabled")`.
  - The card lookup times out on "a workflow titled [NAME], or only one listed and its title containing that, searching [TEXT]". It does not print the titles it found.
  - `workflow_delete_by_name` times out on "delete item of workflow [NAME]", and a missing download link fails with "Download button of workflow [NAME] has no href".
  - Selector waits name their selector. A save that never finishes reads "Timeout waiting on CSS selector [#workflow-save-button:not([data-loading])] to become present."
  - `workflow_editor_click_save` raises "The workflow editor reported an error on save: ..." with the error modal's text when a save fails. It returns normally when the "Workflow has errors" dialog opens, as its docstring says; the test then fails at its next check of the saved workflow.
  - The other new assertions compare or print the value they read.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the one unit test checks inputs and outputs without mocks, and the E2E tests check what Galaxy shows, serves or saves.
  <details>
  <summary>Evidence</summary>

  | Test | Outcome checked |
  |---|---|
  | `test_search_term_leaves_out_what_the_search_reads_as_a_filter` | Search text for a training workflow's title, a name without a colon and a name with two |
  | `test_open_by_part_of_name_with_colon` | The preview of the right workflow opens with another one listed |
  | `test_open_by_name_of_short_words` | The same, for a name the server's search ignores |
  | `test_download` | The link's address, the attachment header and the workflow served |
  | `test_publish_workflow` | The workflow is published and listed under Public workflows |
  | `test_report_tab`, `test_report_tab_with_collections` | This run's own inputs and outputs, by id, in the right table and row |
  | `test_hide_output` | The saved step gains, then loses, its `HideDatasetAction` |
  | `test_set_parameter_at_runtime` | The saved tool state holds a `RuntimeValue` |

  `test_download` does not click the button, since the test framework cannot receive a browser download. The two editor tests stop at the saved workflow and do not run it.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? N/A for baseline tests; the nine helper, refactor and test hook commits come before the first new E2E test.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. The only product code changes are two attributes that tests select on.
- [x] Who hits this in practice and what is the evidence? Developers writing or running workflow browser tests; the two open-by-name tests time out with `dev`'s helpers.
  <details>
  <summary>Evidence</summary>

  - The workflow list's search reads the text before a colon as a filter, so a title such as "GTN Training: Workflow Reports - Galaxy 101 For Everyone" could not be searched for as typed.
  - The server drops unquoted search words under four characters (`DEFAULT_MIN_RAW_TERM_LENGTH` in `lib/galaxy/util/search.py`), so a name like "Cat run" never narrowed the list.
  - The branch notes record both open-by-name tests timing out on `dev` and passing here, under Playwright.
  - Saves in editor tests were followed by fixed sleeps of 1 or 10 seconds. The notes record the editor test file taking 2027 seconds with the new wait, against 2653 before.
  - On `dev`, `test_download` clicked the button and checked nothing (its TODO said so), and the runtime toggle was only checked for visibility.
  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, mainly keeping the fixed sleeps after a save, which cost time on every save and can still read a slow save too early.
  <details>
  <summary>Others considered</summary>

  - **Selecting the report by its existing `.markdown-wrapper` class.** Pages and tool reports render that class too, so the report has its own `data-description`.
  - **Searching for an exact title with a quoted `name:` filter.** Many callers pass part of a name, so it would need a second search as a fallback. A short title beyond the first page of the list still can't be opened by name, as on `dev`.
  - **A real browser download in `test_download`.** Playwright has no download handling in the test framework, and Selenium only sets a download directory that no collected test reads.
  - **Removing the sleeps before some saves as well.** The editor rebuilds a step through a request with no marker in the page, so this needs new state in the client. Those sleeps stay.
  </details>
