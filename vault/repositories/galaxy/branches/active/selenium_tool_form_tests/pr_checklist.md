Run via Claude Opus 5.6 (claude-opus-5-6) at high effort.

- [x] What does the user see when it fails? The user here is a developer with a failing test, and nearly every new helper names the field, selector or version it was waiting for.
  <details>

  - Passing a list to a field that takes one dataset raises `ValueError`: "input1 takes one dataset or collection, not [3, 62]" (`tool_form_filler.py:106`).
  - A wrong pick reports what the field shows, for example "f1 shows [...], not hid 3" (`tool_form_filler.py:117` and `:135`).
  - `tool_form_select_version`, `tool_form_wait_for_version` and `tool_form_toggle_favorite` time out with the selector, which contains the expected version or favorite state.
  - Selenium's `assert_disabled` names the element that is enabled or missing (`has_driver.py:242` and `:246`).
  - Playwright's `assert_disabled` names the element that is enabled, as Selenium's does (`has_playwright_driver.py:411`), and the timeout for a data field's mode button gives the button's selector (`tool_form_filler.py:159`).

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. All five drive a real browser against an HTML fixture and check the outcome, with no mocks.
  <details>

  - `test_assert_disabled_by_aria_disabled` and `test_assert_disabled_fails_when_enabled` check the verdict on a button in the page.
  - `test_clear_empties_an_input` reads the input's value, and `test_clear_of_an_empty_input_presses_no_key` reads the page's own log of key presses.
  - `test_fill_refuses_a_list_for_a_field_without_multiple_datasets_mode` calls the public `tool_form_fill` and matches the error a test author would see.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes. The first commit, `b1182dbeb36`, only adds two tests of behavior `dev` already has.
- [x] Are the comments free of excess archeology? Yes. The added comments and docstrings describe current behavior, not earlier versions of the code.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? Two test comments mention current product behavior that is recorded as a bug, to explain why the test is set up as it is.
  <details>

  - `test_tool_form.py:455` says the newer version badge does nothing after a switch from the versions menu, which is why the test clicks it on a rerun's form.
  - `test_tool_form.py:909` says the panel lists every tool when no favorite is left, which is why the test starts with two favorites.
  - Four other comments explain fallbacks for older Galaxy servers, which `galaxy.selenium` also drives: `navigation.yml:611`, `:1116` and `:1181`, and `navigates_galaxy.py:2965`.

  </details>
