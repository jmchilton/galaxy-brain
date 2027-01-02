Run via Claude Opus 5.6 at the session's default effort.

# Test challenges debrief

The second look at the tests, after short rows were added. The new test is now a small table of two rows. No other test needed a change. Commit: `3b0868dd693`.

## Changed

**The test of a row that ends early.** It built a table of 23 lines, because the separator isn't found in a small table whose rows differ in length. If the cells are in quotes, it is found, so a header and one short row are enough. The test now compares the whole row:

- The optional number is `null` and the optional text is `""`.
- The required cell stays missing.

Without the fix it now fails at this comparison. Before, it stopped at a cell that wasn't there.

The test doesn't depend on how `sample_sheet_table_headers_26_2` finds the separator. That branch's code finds it in this text too.

## Considered and not done

- **A short row in the browser test:** on this base, the small pasted table couldn't be read with one. The client does nothing special with such rows, and the unit test covers the server.
- **An API test:** the endpoint hands the file to `parse_workbook`, which the unit tests call. The browser tests use both requests on a real server.

## Kept

- **Server:** each column of the shared list is parsed with an empty cell in a text file, and with a cell of spaces in a text file and in an Excel file. Required columns and empty Excel cells have short tests of their own.
- **Client:** the same list is checked by clearing a cell with `parseSampleSheetValue`. `initialValue` is tested for required columns and for defaults. None of these tests use mocks.
- **Browser:** one test pastes a table and empties a cell, and one leaves all cells of a sheet of links alone.

## With and without the fix

I ran the server's tests with the parser of the base branch. 59 of the 162 tests in the file fail, each at its own assertion. The baseline tests pass there. The client and browser tests haven't changed since the [first round](earlier_drafts/1/test_challenges_debrief.md), which checked them.

## Results

- **Parser and check:** 186 passed.
- **Client, `Collections/sheet`:** 76 passed.
- **Browser tests, `vue-tsc` and mypy:** not run in this step.
