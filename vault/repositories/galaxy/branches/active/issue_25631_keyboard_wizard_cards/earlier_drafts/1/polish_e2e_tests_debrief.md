# E2E test polish debrief

Run via Opus 5.6 at high effort.

The keyboard tests now wait on `navigation.yml` selectors for the selected card, share the step that opens the sample sheet builder, and check what ends up in the sheet. They haven't been run since these changes.

- **Selectors:** added `data_import_source_selected`, `selected_format` and `selected_destination`. They replace reading `aria-pressed` right after a key press, which could run before the page updated.
- **Shared step:** `_open_sample_sheet_wizard` is used by the keyboard test and `_open_collection_selection_dialog`.
- **Stronger ending:** the sample sheet test checks that the first row is the collection's element (`reads`), not just that a row exists.
- **Shorter path:** dropped a Shift+Tab step that went round the whole page to get back to the same card. The history export test covers Shift+Tab.
- **Starting point:** the history export test picks the other format by mouse first, so the keyboard starts beside the cards instead of tabbing through the tool panel.
- **Screenshots:** added the focused format card and focused destination card. The sample sheet test already had two.
- **No sleeps, no DOM changes:** the tests have no sleeps, and the cards' existing data attributes were enough.
- **`tab_to`** is unchanged and still identical on all three branches.
- **`schema.ts`** (navigation types) not updated: it is already behind `navigation.yml` on `dev`, and only the Python tests use these selectors.

## To run

- `lib/galaxy_test/selenium/test_workflow_run_inputs.py::TestWorkflowRunInputs::test_sample_sheet_from_existing_collection_with_keyboard`
- `lib/galaxy_test/selenium/test_workflow_run_inputs.py::TestWorkflowRunInputs::test_sample_sheet_from_existing_filters_on_collection_type`
- `lib/galaxy_test/selenium/test_history_export.py::TestHistoryExport::test_history_export_wizard_with_keyboard`

If the last one can't reach "RO-Crate", check where Shift+Tab starts after the mouse click.
