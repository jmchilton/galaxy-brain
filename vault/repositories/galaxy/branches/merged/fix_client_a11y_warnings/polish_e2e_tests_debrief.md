Run via Claude Opus 5.6 at medium effort.

The branch's E2E tests now find elements by state or `data-description` instead of styling, position or text; two of the three uncovered keyboard cases were added, and the section filter test, which could pass on stale results, was rewritten.

## Commits (local, on top of `f499ec8a4bc`)

- `06c0ae75936` fixup! Baseline tests: keyboard, range selection and section actions
- `efac67294ba` fixup! Underline links in rendered HTML. It holds the library description hooks, which touch lines an earlier fixup of that commit added.
- `7c700ef5571` Find selected history items by the state of their select button. It is separate because `aria-pressed` doesn't exist on the base.

If the baseline commit moves to the front when squashing, its hooks in `ToolSection.vue` and `ContentOptions.vue` probably conflict with the commits that rewrote those lines.

## Selectors

- Selected history items: `aria-pressed` on the select button, not the icon class.
- Selected history cards: the card's checked checkbox, not `.g-card-selected`.
- "Show Sections", "Show full section", "Delete collection and elements": new `data-description`.
- Recent tools label: new `data-label-id` on `ToolPanelLabel`.
- Library description in `test_rendered_markup.py`: new `data-description` on the text and its "(more)" button, with `navigation.yml` entries. The test looks only at the sanitized text, so it no longer excludes `.more-text-btn`.
- `show_sections_button` is now `toggle_sections_button`, and `tool_links` is gone. This branch added both and nothing else used them. No older entry was renamed.

## Tests

- `test_items_respond_to_the_keyboard`: Enter on an item's select button selects it and doesn't expand it.
- `test_shift_arrow_extends_the_selection`: an arrow key on a card's checkbox doesn't move to another card.
- `test_show_full_section_from_search_results`: the old check, that any tool is listed, was met by the results of the search before. It now searches for `id:filter` and waits for the unsectioned match to go and the section's tool to stay.
- Screenshots added to both tool panel tests.

There were no sleeps to replace.

## Not done

- Starting a range from a card whose checkbox was used before: still uncovered. It needs its own test, because the existing range tests start from a clicked card.
- The two wizard `select_file` XPaths still use the `g-card-clickable` class. It marks state, and changing it means rerunning the zip and file set wizard tests.

## Runs

- Playwright against a local Galaxy and Vite: all seven new tests and both tests in `test_rendered_markup.py` pass. They ran before the changes were split into commits; the content is the same. The section filter test failed in the last full run and passed twice after its rewrite.
- Removing the guard each new check covers (in `ContentItem.vue` and `selectedItems.ts`) makes its test fail. The history one fails at the selection check, before the check that the item stays collapsed.
- Unit: 69 tests in 5 specs for the library, tool panel and history item components pass. ruff, black, prettier and eslint pass.
- Not run: the Selenium backend, the rest of the E2E suite, the type-check, and the full unit suite.

## Product bug noticed (not from this branch)

"Show full section" can list the wrong section. It searches for `section:<name>`, matched against each tool's `panel_section_name`, which is empty for a tool that `tool_conf.xml` lists both in a section and outside one. In the test tool config, "Test Section" then shows only the tool from "Test Section with Multiple Versions".
