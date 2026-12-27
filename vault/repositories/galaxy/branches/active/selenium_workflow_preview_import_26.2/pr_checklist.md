Run via Claude Fable 5.2 at medium effort.

- [x] What does the user see when it fails? A developer sees a timeout naming what was waited on, or an assert that prints the offending values.
  <details>
  <summary>Details</summary>

  The branch changes no application code, so the "user" is the developer reading a failing test.

  - Custom waits carry descriptions that go into the timeout message: "an imported copy of the public workflow" and "the imported workflow's run page".
  - Component waits (`preview_import_button`, `preview_run_button`, `workflow_run.import_button`, `workflow_preview_container`) time out naming the `navigation.yml` component and its selector.
  - The copy-count asserts print the data: `assert len(copies) == 1 and self.name_1 in copies[0]["name"], copies` and `assert len(imported_ids) == 1, imported_ids`.
  - The remaining asserts are bare comparisons (`aria-disabled`, `title`, `id=` in the URL, `trs_tool_id`, `trs_version_id`); pytest's assertion rewriting shows both sides.
  - `assert_success_message(contains=...)` reports the message text it found.
  - `@selenium_test` saves a screenshot and page state on failure, as for every test in these files.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A - the branch adds browser tests only, no unit tests.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes - `d4b6904c585` leads with the tests and three selectors; `d7af0650dd1` follows with the shared helper.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
