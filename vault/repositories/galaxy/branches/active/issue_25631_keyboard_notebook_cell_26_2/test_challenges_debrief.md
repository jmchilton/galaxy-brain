Run via Opus 5.6 at high effort.

# Test challenges debrief

Kept the branch's one browser test and fixed a wait in it that could never succeed. Nothing was dropped or moved to another layer.

The edited test has not been run in a browser since these changes.

## Changed in `test_cell_code_can_be_edited_and_left_with_keyboard`

- **Broken wait:** after leaving the cell, the test waited for the hint to be hidden. The hint's empty line is always kept, so it counts as visible on both Selenium and Playwright, and the wait would time out. It worked while the hint used `visibility: hidden`, before the review changes. The test now waits for the hint's text to be empty.
- **Line numbers:** the way back out used to be two Shift+Tab presses with one check at the end. It now checks each stop: focus on the line numbers with no hint, then out of the cell. This covers the review finding that the hint was wrong on the line numbers.

## Challenged and kept

- **Unit tests:** the branch adds none, and `CellCode.vue` doesn't need one. Focus order and Ace's key handling need a real browser.
- **Red without the fix:** `tab_to("Editor content")` finds no such stop, because Ace keeps Tab for indenting. The implementer saw this failure. On the untouched base the test would stop earlier, at the new `data-description` on the editor switch.
- **Helpers:** page setup uses `dataset_populator.new_page` and `navigate_to_page_editor`, like the tests around it.
- **`tab_to`:** unchanged, and the same as on both sibling branches. `test_workflow_editor.py` only loses its own copy.

## Checks

- Markdown vitest: 127 passed in 18 files.
- ruff, black and isort pass on the three changed Python files. prettier passes on the changed client files, and eslint gives no errors.
