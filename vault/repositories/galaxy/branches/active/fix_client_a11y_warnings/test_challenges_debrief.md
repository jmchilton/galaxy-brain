Run via Claude Opus 5.6 at medium effort.

Most new unit tests assert what a user or screen reader gets and stay; the ones that faked browser focus, repeated a constant or passed without the branch were dropped or rewritten, and seven E2E tests were added.

## Dropped

- `selectedItems.test.ts`, "list of clickable cards" (4 tests): they mocked `focus()` to imitate browser event timing, and the old cards passed the same behaviour. Replaced by E2E. Not carried over: starting a range from a card whose checkbox was used before, and arrow keys pressed on a card's checkbox.
- `GCard.test.ts`, "moves focus given to a clickable card to its button": covered by the shift-arrow E2E test.
- `ContentItem.test.js`, "toggles on Enter and Space, and passes other keys on": passed on the base. Replaced by E2E, except for Enter on an inner button being ignored.
- `ToolSourceDisplay.test.ts`, theme test: compared a colour constant with itself through a Monaco mock. Only the Storybook axe lane can judge the contrast.
- `vSanitizeHtml.test.ts`, marker attribute: `test_rendered_markup.py` now checks that the link is underlined.
- `FormElement.test.js`, the `text` row: passed on the base.

## Rewritten

- `GCard.test.ts`: names are checked with `toHaveAccessibleName`; nesting is checked for any control inside any button; the two "is left out" rows, which passed on the base, became one test that disables a clickable card.
- `ContentItem.test.js`: name and state through the accessible name and description.
- `UploadFileRow.test.ts`: looks for the card's button instead of reading a `GCard` prop.
- `FormColumnDefinition.test.ts`: also checks that the label's target exists.
- `FormSelect.test.js`: one parametrized test with a branch and a console spy became one test here and one in `FormSelectMany.test.ts`. The suite already fails on console warnings.

## Added (E2E)

In the commit "Baseline tests: keyboard, range selection and section actions":

- `test_history_panel.py`: `test_items_respond_to_the_keyboard`, `test_shift_click_selects_a_range`, `test_delete_collection_with_its_elements`.
- `test_histories_list.py`: `test_shift_click_selects_a_range`, `test_shift_arrow_extends_the_selection`.
- `test_tool_panel_search.py`: `test_show_full_section_from_search_results`, `test_recent_tools_label_toggles_and_clears`.

No existing E2E test covered these. `test_rendered_markup.py` gained the underline check.

## Failing without the branch

The non-test client source (and, separately, the `vue-multiselect` patch) was restored to `fb9c5c3aa8f` and the tests run.

Passing on the base:

- The seven E2E tests above. They guard behaviour that the new markup had to keep, hence "Baseline tests". That commit sits on top of the branch; move it to the front when squashing. Making `selectedItems.ts` ignore the card's button makes the histories shift-click test fail.
- All four tests in the new `DataDialogSearch.test.ts`: they guard the debounce that `BFormInput` used to provide and the branch now implements. Kept; they belong with the baseline tests.
- `BroadcastsOverlay.test.ts`, "shows a heading only for a subject", row "Maintenance on Friday": the control for the empty-subject row.
- `DatasetInformation.test.ts`, "file size should be formatted": an existing test, made independent of markup.

Failing on the base, but not at an `expect`:

- `GCard.test.ts` (keyboard and naming), `UploadFileRow.test.ts` (clickable), `DatasetCopy`, `GroupForm`, `BroadcastForm`, `LibraryEditField`, `GTable`, "offers its click action" in `ContentItem`, and the label clicks in `ToolBoxSearch`: `get()` finds no such button, label, legend or hidden heading. That missing element is the defect or the new control.
- The two numeric select tests: the suite's console check reports the prop warning.

## Runs

- E2E: Playwright backend only, against a local Galaxy and Vite, using a sibling worktree's Python environment. Each new test and the edited one passed on the branch. Not run: the Selenium backend, and the rest of the E2E suite.
- Unit: all 32 changed client specs pass on the branch; the 10 edited here were rerun after the edits. Type-check, eslint, prettier, ruff and black pass.
- Not covered by a test in this branch: contrast and 24px targets, which only the stacked Storybook axe lanes check.
