Run via claude-opus-5-6 at high effort.

- [x] What does the user see when it fails? Test and script authors get an exception that names the problem, except that a bad component path reports only the missing segment.
  <details>

  - **Uploaded hids after `select_target_history`:** `AssertionError: Uploaded hids are only known for uploads into the current history.` It is raised before the upload starts, so nothing is half done.
  - **Uploaded hids with nothing staged:** `AssertionError: No staged upload items found. Stage files or content before starting the upload.` This is also raised before the upload starts. A composite upload with no slots filled skips this check and times out waiting for the Start button to be enabled.
  - **An uploaded dataset that never becomes ok:** the existing history panel timeout, `Failed waiting on history item 6 state to change to [ok] current state [error].`
  - **An extraction checkbox or star that doesn't flip:** `TimeoutAssertionError: Timed out after … seconds waiting on extraction card checkbox for job <id> to toggle.` The default wait is 5 seconds. These helpers used to return without checking.
  - **`resolve_component` on a bad path:** `AttributeError: Failed to find referenced sub-component/selector/label/text [nope]`, or `Could not find child [nope] in {…}` below a selector. A path that continues past a label or text raises `KeyError: … has no child [title]`. None of them gives the full path.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes.
  <details>

  - `resolve_component`, `resolve_component_locator` and `sub_components` are checked on real component trees, with the expected selectors written out for each path.
  - `build_url` is checked on contexts built through their constructor, with only the browser launch stubbed.
  - `playwright_locator` and `SmartComponent.resolve_component` run in a real browser against fixture pages.
  - The "no test framework" check imports the modules in a fresh interpreter that refuses `galaxy_test` and `pytest`.
  - The uploaded hids have no unit tests. Browser tests assert them for a composite and a paired collection upload, and assert the error after `select_target_history`.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes.
  <details>

  The first commit, `62ca0f59568`, only touches three files under `test/unit`. Its seven new tests pass on an export of that commit, whose library code is the same as that of the `dev` commit it branches from.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
