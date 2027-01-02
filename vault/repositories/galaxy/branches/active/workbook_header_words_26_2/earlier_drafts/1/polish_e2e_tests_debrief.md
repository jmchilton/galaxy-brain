# Polish of the browser tests

Run via Claude Opus 5.6 at low effort.

With Selenium, one of the three browser tests checked a different name than it said. It is fixed, and the other two needed no change.

## Fixed: column names in the workflow editor

`test_collection_input_column_names_galaxy_reads_itself` checks that a column can't be called "Genome build" but can be called "Genotype".

- **Problem:** with Selenium, the second name was typed after the old one, so the test checked `conditionGenotype`. It never tried "Genotype" itself. Selenium's way of clearing a field also leaves it, and the field then shows its old name until the form is updated half a second later.
- **Fix:** the test clears the field with backspaces, using the existing helper for this, and checks what the field holds after typing each name.
- **Result:** passes with Selenium and Playwright. With the new check but the old way of clearing, it fails with Selenium.
- **Commit:** 25d9e9baf9c, a fixup of "Match the headers of import sheets by whole words".

## Checked, no change

- **Selectors:** all three tests use `navigation.yml`. The one new entry, the file input for a sample sheet's workbook, uses a description that the page already had.
- **Waiting:** no sleeps.
- **Screenshots:** each test takes one. They show the ignored columns missing from the grid, the three rules that are left, and the message about the name.
- **Shared steps:** opening a sample sheet from the run form is repeated in older tests too. I left that alone, because `fetch_import_failures_26_2` rewrites those lines.

The other two tests weren't run again, as they didn't change.
