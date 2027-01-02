Run via Claude Opus 5.6 at the session's default effort.

# Test challenges debrief

The tests now go through the code that reads a cell, not the helper functions behind it. There are fewer of them, and the browser test does one more thing. Commits: `380c332b368` and `f0a4f02bbfa`.

## Changed

- **The shared list of columns, server:** it was checked by calling `accepts_empty_text`, which doesn't exist without the fix, so the whole test file couldn't be loaded there. Now a sheet with each column is parsed. Each is tried with an empty cell in a text file, and with a cell of spaces in a text file and in an Excel file.
- **The shared list, client:** it was checked by calling `acceptsEmptyText`. Now a cell of each column is cleared with `parseSampleSheetValue`, and so are those whose expressions the client can't read. `emptyCells.test.ts` is gone, and `acceptsEmptyText` is no longer exported.
- **Browser test of a pasted table:** it also empties a filled cell in the sheet. Before, only unit tests with a stand-in for the grid did that.

## Dropped

- **Server:** four tests that went through some of the same columns one by one, and one that ran the server's check on the result. The browser tests import such sheets for real.
- **Client, `initialValue`:** what an untouched optional cell holds. The browser test of a sheet of links covers it. The tests for required columns and for defaults stay.
- **Client, `parseSampleSheetValue`:** one test of a single validator, which the list covers.

## With and without the fix

- **Server:** 58 of the 69 new cases fail without it, each at its own assertion. The other 11 are empty cells in columns that accept empty text, which the fix must not change.
- **Client:** 12 tests fail without it, each at its own assertion. Two of them are older tests whose expected value changed.
- **Baseline tests** pass without it.
- **Browser tests,** by reasoning: without the fix the cells are sent as `""`, the server refuses the sheet, and the message that the collection was created never comes.

## API test

Not worth having. The endpoint hands the file to `parse_workbook`, which the unit tests call, and the server's check of the values didn't change. The browser tests go through both requests on a real server.

## Left alone

Opening the run form and pasting a table takes the same few steps in two older tests in `test_workflow_run.py`. A shared helper would fit, but those tests aren't this branch's.

## Results

- **Parser and check:** 185 passed.
- **Client, `Collections/sheet`:** 76 passed.
- **Browser tests:** both pass with Playwright and with Selenium. The first Selenium run failed, as its way of clearing a field went unnoticed by the grid. The test now presses keys.
- **Types:** `vue-tsc` is clean. mypy has one error, in `notification.py`, which the branch doesn't touch.
