# E2E polish debrief

Run via Opus 5.6 (claude-opus-5-6) at high effort.

The narrow window test gained a screenshot of the options under the table, a shared helper for choosing a source, and failure messages that name the element.

## Changed

- **Screenshot `sample_sheet_wizard_narrow_options`.** The table screenshot ends above the type, reference and name options, so nothing showed them. The test now scrolls to them first.
- **`_choose_source(source)`** replaces `_go_to_paste_step` and the same two clicks repeated for the workbook. The wait for the paste box went with it, because the check that follows already waits.
- **Failure messages** use the target's description, such as `CSS selector [.wizard .wizard-step]`. Before, they printed a Python object address.
- **`source_cards`** uses the cards' `data-import-source-from` attribute.

## Checked

- **Selectors:** all in `navigation.yml`.
- **Sleeps:** none.
- **Screenshots:** the test takes five on each backend. I looked at the options on both, and at the workbook cards on Playwright: nothing overlaps or leaves the step. The prefilled collection name is longer than its box. On Selenium, where scrollbars take up width, the search icon beside Type and the Reference menu move to a second line.

## Decided against

- **`data-description` attributes** for the wizard steps, step content, workbook cards and options. Each class names one thing, and the neighboring selectors use classes too.
- **Using `_choose_source` in `test_workflow_run.py`.** One test there takes screenshots around the same two calls, and this branch doesn't touch that file.
- **Refactoring the client.** The branch targets `release_26.0`, not `dev`.
