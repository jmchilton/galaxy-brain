Run via Claude Opus 5.6 (claude-opus-5-6) at high effort.

- [x] What does the user see when it fails? The user here is a developer with a failing test, and the waits name what they were waiting for, though three don't say what the page had instead.
  <details>

  - Steps in the More panel time out with a selector that contains the activity and the action, for example `.activity-settings-item[data-activity-id="libraries"] [data-description="hide activity"]` (`navigation.yml:125`).
  - `wait_for_path` reports "Timed out after N seconds waiting on the browser to be at [/about]" (`navigates_galaxy.py:402`). It doesn't give the URL the browser was at.
  - The width waits report the expected or previous width, not the current one (`test_panels.py:102` and `:113`).
  - The search waits report "the More panel to list the title match", without the ids expected or listed (`test_activity_bar.py:282`).
  - One check, `libraries.assert_absent_or_hidden()` (`test_activity_bar.py:105`), fails with a bare `AssertionError`. That is how the existing driver method works; the traceback gives the line.
  - When an errors directory is configured, the existing test framework also saves a screenshot and the DOM for each failure.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A, the branch adds and changes no unit tests, only browser tests.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A, every test covers behavior `dev` already has, and the client changes only add attributes for the tests to select on.
- [x] Are the comments free of excess archeology? Yes. The added comments and docstrings describe current behavior, not earlier versions of the code.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One test comment mentions a current product bug, to explain why the test doesn't reopen a panel itself.
  <details>

  - `test_activity_bar.py:186` says the workflow editor closes its Options panel when its activities change, so the reset that follows has to open it again. The test doesn't assert that the panel closes, so it still passes if that is fixed, but the comment would then be out of date.

  </details>
