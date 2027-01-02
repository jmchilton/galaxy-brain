Run via Claude Opus 5.6 at the session's default effort.

The browser tests of this branch needed no changes.

# Polish E2E tests debrief

I read `lib/galaxy_test/selenium/test_sample_sheet_empty_cells.py` at `5b51132b33a` against each point of the process. I did not run the tests again, as nothing changed.

- **Selectors:** all come from `navigation.yml`, and all were there before this branch.
- **Sleeps:** none. The tests wait for elements, and the check of a row is retried while the sheet changes.
- **Shared steps:** both tests use the same helper methods in the class.
- **Screenshots:** each test takes one of the filled sheet before the import.
- **DOM:** the grid already marks each cell with its row and column, and the message after the import has a `data-description`. The tests need nothing more.
- **Client:** no refactoring would make the tests simpler.

The text check skips the Treated column, because its cells are checkboxes. Its values are checked in the imported collection.

## After both branches are merged

`sample_sheet_table_headers_26_2` adds `workflow_run_open_sample_sheet_source` to `RunsWorkflows` in `framework.py`. This test works without it, and a copy here would conflict. Whichever branch is merged second can make two small changes:

- **Opening the source:** `_open_pasted_table` can call that helper in place of its own clicks up to the text area.
- **Import and check:** `_import_and_check_samples` is nearly the same in `test_sample_sheet_tables.py`. The part that imports the sheet and reads the collection could move to `RunsWorkflows` too.
