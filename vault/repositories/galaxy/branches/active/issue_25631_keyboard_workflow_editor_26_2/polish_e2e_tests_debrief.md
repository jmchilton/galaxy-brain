Run via Opus 5.6 at high effort.

# E2E polish debrief

Reviewed the two changed browser tests and changed nothing.

- **Selectors:** none are written by hand. The inspector, its close button, the label field and the canvas come from `navigation.yml`. The step, menu and disconnect controls are found by their accessible names, which is part of what the test checks.
- **Shared helpers:** `tab_to`, `assert_focused_text_is` and `assert_focused_label_contains` are each used more than once. `tab_to` is the same on all three #25631 branches.
- **Waits:** no sleeps. Every focus check retries, and the connection checks wait. `tab_to` reads the focus once per Tab, which is fine because Tab moves it at once.
- **"No inspector is open"** is checked once, just before the Enter that opens it, so it covers every key press before that.
- **Screenshots:** one, of the focused step. Other tests already capture the editor and the inspector.
- **The corrected name:** "Disconnect Concatenate Dataset" is right. The button uses the input's label on screen, and `catWrapper.xml` labels `input1` "Concatenate Dataset".

## To run

- `lib/galaxy_test/selenium/test_workflow_editor.py::TestWorkflowEditor::test_open_step_and_connection_menu_with_enter`, on Playwright and Selenium. It hasn't passed in full yet: the steps after closing the settings haven't run with the corrected name.

`test_aria_connections_menu` passed on both, and nothing it covers has changed since.
