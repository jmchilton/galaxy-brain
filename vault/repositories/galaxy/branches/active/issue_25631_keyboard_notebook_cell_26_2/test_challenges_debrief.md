Run via Opus 5.6 at high effort.

# Test challenges debrief

Kept both browser tests and added one check: the custom tool editor's label for screen readers must contain the same keys as the hint on the page.

The edited test passes on Playwright and Selenium.

## Changed

- **`test_editor_can_be_left_with_keyboard`:** it only read the visible hint. The hint is hidden from screen readers, which get the keys from the editor's label instead, and nothing tested that.

## Challenged and kept

- **Unit tests:** the branch adds none. Focus order and the editors' own key handling need a real browser.
- **Red without the fix, by reasoning:**
  - `test_cell_code_can_be_edited_and_left_with_keyboard`: `tab_to("Editor content")` finds no such stop. On the untouched base it stops earlier, at the new `data-description` on the editor switch.
  - `test_editor_can_be_left_with_keyboard`: there is no hint to read. The shortcut itself is Monaco's and works on the base, so the hint and label are what this test protects.
- **`paste_tool`:** it now asks the browser for its select all key. On this Mac that is the same key as before, and no test data or assertion changed.
- **Helpers:** setup uses `dataset_populator`, `navigate_to_page_editor` and `open_tool_editor`, like the tests around it.

## Not tested

Removing the empty Tab stop around each cell. A test could only check that an attribute is gone.

## Failures of `test_create_custom_tool` and `test_run_custom_tool`

**Update after a Selenium run:** both tests fail there too, in regular Chrome, so it isn't only the crash described below. The browser log repeats `Cannot read properties of undefined (reading 'toUrl')` from the YAML editor's loader, which suggests the local dev server rather than Galaxy's code. `test_create_custom_tool` also failed with the base's `CustomToolEditor.vue`; `test_run_custom_tool` wasn't tried with it. CI, with a built client, should settle it.

On Playwright: the browser crashes, so the save can't finish. This isn't Galaxy refusing the save.

- All four saved failures say `Target crashed` when taking the last screenshot.
- macOS has a matching crash report for each (`chrome-headless-shell`, `EXC_BREAKPOINT`), all at the same address in the browser's own code. That points to a browser bug rather than load on the machine.
- The worktree's Playwright pins Chromium 153.0.8010.12 (build 1243).
- Not known: what in the test sets it off, or whether other builds crash. Running the two tests on Selenium, or with another Chromium build, would tell.

## Checks

- vitest for `components/Tool` and `components/Markdown`: 316 passed in 54 files.
- ruff and black pass on `test_custom_tools.py`.
