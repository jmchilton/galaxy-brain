Run via Claude Fable 5.2 at high effort.

- [x] What does the user see when it fails? Parsing no longer fails on a typed Excel cell; a cell left for validation loads as it is and is rejected when the collection is created, e.g. `2026-01-15 was not an integer as expected`.
  <details>

  The branch adds no error of its own. `_boolean_from_excel_text` raises `ValueError("Not a boolean: ...")` (`sample_sheet_workbook.py:328`), which `_typed_column_value` catches (`:299`), so that text never reaches a user.

  Fetch workbooks (`/api/tools/fetch/workbook/parse`): every cell becomes text, so nothing is left to fail on a cell's type. A date in the URI column arrives as `2026-01-15`; the parse step does not check URIs, and what the upload then reports was not traced. A numeric header cell such as `2024` is now an unrecognized title and its column is skipped, like any other unrecognized title, with no parse log entry.

  Sample sheets (`/api/sample_sheet_workbook/parse` and the same for an existing collection): parsing succeeds and these values come back for validation to reject:

  - a date or a boolean in an `int` or `float` column, as text (`2026-01-15`, `TRUE`),
  - text that is not a number of the column's type, such as `3.0` typed as text in an `int` column,
  - a decimal such as `1.5` in an `int` column, as the number,
  - in an Excel `boolean` column, text that is not true, false, 1 or 0 (`badbool`), or another number (`2`, as the text `2`).

  What follows:

  - The grid shows the value in its cell without marking it. `SampleSheetGrid.vue` checks a cell only when it is edited (`setCellValue`, `:191`).
  - On Create, for a sheet over existing datasets or an existing collection, `validate_column_value` (`sample_sheet_util.py:128`) raises `RequestParameterInvalidException` and the wizard shows `Failed to create sample sheet collection for supplied input. 2026-01-15 was not an integer as expected.` (`SampleSheetWizard.vue:556`). The message names the value but not the row or column.
  - For a sheet of URIs the rows travel in the fetch request and the same check runs when the collection is filled from the upload job. How that failure is shown was not traced.

  Unchanged from `release_26.2`, and still without a useful message:

  - An empty optional `int`, `float` or `boolean` cell in a text file (CSV, TSV or a pasted table) is `""`, and creation fails with ` was not an integer as expected`. The same cell from Excel is `None` and is accepted. Whether such a cell should read as empty is an open question for the maintainer; this branch does not change it.
  - Boolean text that is neither true nor false in a text file is read as false, with no message.
  - A numeric `0` or a `FALSE` cell in the column whose empty cell ends the sheet (the first URI column, or the element identifier of an existing collection) ends the sheet at that row, with no message (`sample_sheet_workbook.py:655`, `fetch/workbooks.py:320`). `workbook_blank_rows_26_2` fixes this.
  - `SampleSheetWizard.vue` `handleWorkbook` sends a failed parse of an uploaded sample sheet only to `console.log` (`:106`). Before this branch a date cell reached that path as an unhandled pydantic `ValidationError`. `workbook_blank_rows_26_2` shows the reason to the user.

  Established by reading the server and client code. Nothing was run and no browser was used.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they write real `.xlsx` and text workbooks and assert the rows the public parse functions return, without mocks.
  <details>

  - No test calls `cell_value_to_text`, `_typed_column_value`, `_cells_to_text` or the boolean readers. `test_workbook_util.py` has no net change. The API test (`lib/galaxy_test/api/test_tools.py:990`) posts a real workbook to the parse endpoint.
  - The five template tests come closest to the implementation. They read `number_format` from the workbook `generate` returns (`test_fetch_workbooks.py:474`, `test_sample_sheet_workbook.py:593`, `612`, `624`, `652`), the attribute the code sets, and do not save and reload the file. No test can show that a spreadsheet program honors the format.
  - Two tests set openpyxl's private `Cell._value` (`test_fetch_workbooks.py:468`, `test_sample_sheet_workbook.py:642`) to store a whole number as a float, which openpyxl does not write on its own. That ties the setup to openpyxl, not to the code under test.
  - The tests named `..._is_left_for_validation` assert the parsed value only. That validation rejects it is pinned separately in `test_sample_sheet_util.py`. `test_wrong_number_type_in_typed_column_is_left_for_validation` also covers an integer in a `float` column, which validation accepts.
  - The two tests of an identifier of `0` or `FALSE` (`test_fetch_workbooks.py:412`, `test_sample_sheet_workbook.py:571`) put it in the second column, after a URI. They show the value becomes text and the rows around it are kept. The same value in the column that ends the sheet is not tested here; that belongs to `workbook_blank_rows_26_2`.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit, `dbc9cb5f173`, is tests only and holds all seven tests in the diff that hold on `release_26.2`.
  <details>

  - `git show --stat dbc9cb5f173`: the two unit test files only (+158, -1), nothing under `lib/`. `e5b4925f8da`, the refactor, follows it and touches only `sample_sheet_workbook.py`.
  - Seven of its tests are unchanged at the head: `test_parse_tsv_numeric_list_identifiers`, `test_parse_xlsx_empty_cell_stays_empty`, `test_parse_tsv_unrecognized_boolean_text_is_false`, `test_parse_xlsx_unrecognized_boolean_text_is_left_for_validation`, `test_parse_xlsx_empty_cells_in_typed_columns_stay_empty`, `test_number_and_boolean_columns_keep_their_types` and `test_wrong_number_type_in_typed_column_is_left_for_validation`. On the base the fetch parser accepts text and empty cells, an Excel sample sheet's rows are returned as read and a text sample sheet's typed columns go through `_normalize_rows`, so each holds there.
  - Its other six pin what later commits change, and each is rewritten in the commit that changes it: the fetch parser's `ValidationError` on a number, date or boolean, text left as text in typed Excel columns, booleans kept in number columns, numbers kept in text columns, the `ValidationError` on a date, and untyped values from a text file for an existing collection.
  - Every other test in the diff fails on the base. The fetch parser raises `ValidationError` on any cell that is not text and `AttributeError` on a numeric title; the sample sheet parser returns Excel cells as read, so no number is text, no text is typed and a whole float stays a float; and no generated column or cell has the `@` format. They arrive with the change they test, or in the tests-only `3aada6bcc85`, `1c150b7845b` and `1335776dfb1` after it.
  - By reading the base code and each commit's diff; not run.
  </details>
- [x] Are the comments free of excess archeology? Yes.
  <details>

  - No added comment or docstring describes earlier code. The two phrases the previous head had, "as it always has been" and "have always been read", are gone.
  - `sample_sheet_workbook.py:307`, `so that sheets which load keep loading`, gives a reason and not a history; see the next item.
  - `workbook_util.py:105`, `Without it a sample named 001 is stored as the number 1 and 1-2 as a date`, says what the format prevents, not what Galaxy used to do.
  - `# TODO: capture this and log it.` (`sample_sheet_workbook.py:300`) is carried over from the base, which had three copies.
  - The other added docstrings and comments describe the current rules (`_match_rows_to_column_types`, `_is_cell_of_column_type`, `_typed_column_value`, `_boolean_from_excel_text`, `cell_value_to_text`, `_cells_to_text`, `format_column_as_text`, the exponent threshold) or the test setup.
  </details>
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One docstring says the looser boolean reading of text files is kept so sheets that load keep loading, which stops a later reader aligning it with the stricter Excel reader.
  <details>

  `_boolean_from_text_file_text` (`sample_sheet_workbook.py:305`). Aligning the two would turn cells that load now (an empty required boolean cell, `f`, `none` in a required column) into rejected ones.
  </details>
