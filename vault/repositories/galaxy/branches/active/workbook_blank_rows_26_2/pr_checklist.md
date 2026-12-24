Run via claude-opus-5-6 at medium effort.

- [x] What does the user see when it fails? An alert naming the rows to fix, in both wizards and on the sample sheet grid; for a number in an Excel fetch workbook's URI column, only a generic server error.
  <details><summary>Details</summary>

  A row with values but no link gives a 400: `Row 3 has values but nothing in the "URI" column. Fill in that column or clear the other cells.`

  - Fetch wizard upload: an alert, after "There was an error processing the file."
  - Sample sheet wizard upload: the same alert, and the wizard stays on the step it was on.
  - Workbook dropped on the sample sheet grid: the same alert above the grid, and the grid keeps its rows. A file that isn't `.xlsx` or is over 10 MB is ignored there without a message, as on `release_26.2`.
  - Pasted sample sheet table with a header: shown beside the header help. Blank lines are removed before parsing, so the row number doesn't count them.

  A line of a text fetch workbook with fewer cells than the header is not a failure: it reaches the rule builder with its missing cells empty. That includes a note typed below the data, which shows up there as a row. Real parser output for list, paired and dataset workbooks, with the short line directly below the data and below a blank line, all loads through the client's `forBuilder`.

  A number in the URI column of an Excel fetch workbook fails validation of the response, and the alert says "An internal server error occurred (500)" without naming the row. `release_26.2` does this for any number except `0`, which ended the sheet there and now fails the same way.

  The sample sheet grid and pasted table paths were read, not run.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the Python tests parse real xlsx and text workbooks through the public parse functions, without mocks.
  <details><summary>Details</summary>

  `test_parse_reads_xlsx_row_far_below_the_data` also calls `iter_numbered_rows`, to check that empty rows are not visited. The wizard tests mock the server response and the grid, and check what the user sees.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `ea353db7388` changes only tests and passes without the fix.
  <details><summary>Details</summary>

  At that commit the two changed test files gave 48 passed. With the final tests on that commit's code, those 48 pass and 26 fail.
  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
