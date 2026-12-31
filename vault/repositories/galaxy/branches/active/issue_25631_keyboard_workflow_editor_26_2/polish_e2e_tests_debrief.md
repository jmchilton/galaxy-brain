Run via Opus 5.6 at high effort.

# E2E polish debrief

Made `test_open_step_and_connection_menu_with_enter` wait where it could race a re-render, and put its "no inspector" check where it proves more.

## Changed

- Waits for the connection to be drawn before tabbing, so a half-loaded editor can't be tabbed through.
- The focused menu entry's text was read once, right after the key press. It now goes through a new retrying helper, `assert_focused_text_is`.
- The "no inspector is open" check moved from after the first Enter to just before the last one. It now covers every key press before it, and the check after it can't pass on an inspector that was already open.
- `tab_to` is in its own first commit, the same commit (`a0f32e4cfcd`) that `issue_25631_keyboard_notebook_cell_26_2` starts with.

## Not changed

- `test_aria_connections_menu` has three one-time reads of the same kind. It was on the base before this branch, so it was left alone; `assert_focused_text_is` would fit there.
- `tab_to` also reads the focus once per Tab. Tab moves the focus synchronously, so this is fine.
- No raw selectors or sleeps in the new test. Controls are found by accessible name, which is what it tests, so no `navigation.yml` or DOM additions were needed.
- One screenshot, of the focused step.

## To run

The edited test hasn't been run since these changes:

`lib/galaxy_test/selenium/test_workflow_editor.py::TestWorkflowEditor::test_open_step_and_connection_menu_with_enter`
