Run via Opus 5.6 at high effort.

# Baseline refactor

Two test-only refactoring commits now come before the fixes; no client code was refactored.

## Commits, in order

1. `a0f32e4cfcd` **Move tab_to into the shared Selenium mixin.** It was already first and is unchanged. `issue_25631_keyboard_notebook_cell_26_2` starts with the same commit.
2. `e3d5333cfd1` **Retry reading the focused entry of the connection menu.** New. Adds `assert_focused_text_is` to the workflow editor tests and uses it for the three checks in `test_aria_connections_menu`. The helper used to arrive with the step button's commit.
3. `06c5fed2396` Stop Enter on Connect output from changing the connection.
4. `db0ff9cb76c` Let keyboard users open a step in the workflow editor.
5. `7640381c864` Don't offer Connect output in read-only workflow graphs.

The head was `14e4e0eba4d`. Apart from the two edits in `thermo_nuclear_review.md`, the final code is the same.

## Considered and left in the fixes

- **Removing the Enter handlers on the step's header and body:** changes what Enter does on the controls inside a step, so it belongs with the button that replaces them.
- **Acting on keydown instead of keyup in the connection menu:** this is the fix itself.
