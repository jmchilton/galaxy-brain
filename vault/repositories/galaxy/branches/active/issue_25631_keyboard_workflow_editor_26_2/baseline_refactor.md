Run via Opus 5.6 at high effort.

# Baseline refactor

No new refactoring of the base was needed. The two test-only refactoring commits from the first round still come before the fixes.

## Commits, in order

1. `a0f32e4cfcd` **Move tab_to into the shared Selenium mixin.** Unchanged; `issue_25631_keyboard_notebook_cell_26_2` starts with the same commit.
2. `e3d5333cfd1` **Retry reading the focused entry of the connection menu.** Unchanged. Adds `assert_focused_text_is` and uses it in `test_aria_connections_menu`.
3. `06c5fed2396` Stop Enter on Connect output from changing the connection.
4. `db0ff9cb76c` Let keyboard users open a step in the workflow editor.
5. `7640381c864` Don't offer Connect output in read-only workflow graphs. The original scope's alt branch ends here.
6. `8c9ae6843f1` Keep the keyboard focus near the step being edited. This is the re-scope. It was `29eec5165a1`; only its unit tests changed.

## Considered in the re-scope's commit

- **`modules/stepFocus.ts`:** new, and nothing on the base would use it.
- **Falling back to the step's name when its label is empty** (connection menu, inspector title): changes what users see, so it is a fix.
- **Returning the focus to Connect output instead of the terminal around it** (`NodeOutput.vue`): also a fix, because the terminal can't take the focus.
