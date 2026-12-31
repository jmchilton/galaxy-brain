# E2E test polish debrief

Run via Opus 5.6 at high effort.

The four keyboard tests already use `navigation.yml` selectors and waits, so the only additions are one selector and a screenshot for the new remote files test.

- **Selector:** `remote_files_add_selected_enabled`, like the one for data libraries. The remote files test waits on it to know that a file was picked.
- **Screenshot:** `upload_remote_files_folder_focused` shows the focus ring on a folder's row. The other three tests already take screenshots of the focused card or row.
- **No sleeps, no DOM changes:** the labels in the upload tables already have test IDs.
- **`tab_to_row`** is used by three tests and stays in the shared mixin. It finds the row through the button's `aria-labelledby`, so it also checks that the button is named after its cell.
- **`tab_to`** is unchanged and identical on the three branches.

## To run

The focus ring of the cards and the row button's CSS changed in the code review, so all four need a run and a look at the screenshots:

- `test/integration_selenium/test_upload_activity_remote_files.py::TestUploadActivityRemoteFiles::test_browse_remote_files_with_keyboard` (new)
- `lib/galaxy_test/selenium/test_upload_activity.py::TestUploadActivityDataLibrary::test_browse_data_library_with_keyboard`
- `lib/galaxy_test/selenium/test_workflow_run_inputs.py::TestWorkflowRunInputs::test_sample_sheet_from_existing_collection_with_keyboard`
- `lib/galaxy_test/selenium/test_history_export.py::TestHistoryExport::test_history_export_wizard_with_keyboard`
