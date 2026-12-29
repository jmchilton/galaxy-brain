Run via claude-fable-5-2 at medium effort.

- [x] What does the user see when it fails? The same errors as before: this branch changes no message, only how much memory a wide sheet takes to parse.
  <details>

  - The one error raised in the changed code is the `RequestParameterInvalidException` from `read_data_rows` (`lib/galaxy/model/dataset_collections/workbook_util.py:475`, `Row 3 has values but nothing in the "URI" column`). Its text and the rows it names are unchanged. `test_parse_rejects_row_with_identifier_past_many_unrecognized_columns` (`test/unit/app/tools/test_fetch_workbooks.py:388`) pins it for a sheet with 60 unrecognized columns between the URI and the identifier.
  - The failure this branch addresses had no message. A wide, mostly empty sheet made the parse request slow and memory hungry; the commit message of `c75c5e791bd` gives 2.6 s and 532 MB for 16,000 columns by 2,000 rows, now 0.5 s and 288 MB.
  - Loading the xlsx file is untouched and still costs what openpyxl costs (268 MB for a two cell sheet in the commit message's figures), so a very large file can still fail there the way it did before.
  - A short line of a text fetch workbook still gives a row with every column name, None for the cells it lacks (`lib/galaxy/tools/fetch/workbooks.py:335-336`), so the client's `forBuilder` gets the keys it got on the parent. `test_parse_text_row_shorter_than_the_header_past_an_unrecognized_column` (`test_fetch_workbooks.py:378`) asserts the whole row, `"name": None` included.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Mostly: seven of the nine new test cases go through `parse` and `parse_workbook` and assert rows, errors or peak memory; two count openpyxl's private `_cells`.
  <details>

  - Behavior through the public entry points: the wide xlsx and tsv fetch tests (`test_fetch_workbooks.py:358`, `:368`), the short text row test (`:378`), the rejected row test (`:388`) and the parametrized sample sheet test (`test/unit/data/dataset_collections/test_sample_sheet_workbook.py:420`, two cases) compare whole parsed rows, column types and the error text.
  - `test_parse_memory_does_not_follow_the_width_of_a_mostly_empty_xlsx_sheet` (`test_fetch_workbooks.py:439`) measures an outcome, not the code: the `tracemalloc` peak of parsing a 300 column sheet against a 10 column one, allowing 1.5. It is the only test that fails without the fix commit. The coordinator measured a ratio of 1.04 at head and 3.24 on the parent's lib; I did not re-measure. It is a threshold test and parses two 1,500 row sheets.
  - The two `test_parse_creates_no_cells_for_the_empty_positions_of_a_wide_xlsx_sheet` tests (`test_fetch_workbooks.py:399`, `test_sample_sheet_workbook.py:436`) are tied to the implementation. They patch `load_workbook_from_base64` by import path to capture the reader, then read `loaded[0]._workbook.active._cells`, a private attribute of Galaxy's reader and of openpyxl's worksheet. They pass on the parent as well, so they guard the parent branch's property (no cells created while reading) and not this branch's change.
  - `test_parse_reads_xlsx_row_far_below_the_data` calls `iter_numbered_rows([0, 1])` directly (`test_fetch_workbooks.py:335`); that line only follows the signature change.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes: `a310bad79d4` touches only the two test files and its 176 unit tests pass on the parent's lib (measured by the coordinator).
  <details>

  - `git diff --stat 381cb084ddf a310bad79d4`: `test/unit/app/tools/test_fetch_workbooks.py` (+75) and `test/unit/data/dataset_collections/test_sample_sheet_workbook.py` (+51), nothing under `lib/`.
  - Why they hold on the parent: its `ExcelReadOnlyWorkbook.iter_numbered_rows` already reads `_cells` without creating cells, so the two cell-count tests pass; its fetch `_load_row_data` stores None for a column a short text line lacks (`381cb084ddf`), which is the `"name": None` the short row test expects; rows and the error text are the same on both sides.
  - `32909e28272` (refactor) touches three `lib/` files and no tests; 176 tests pass there (coordinator). `c75c5e791bd` (fix) changes `workbook_util.py` and adds the memory test, which fails on the parent's lib and so belongs with the fix; 177 pass at head (coordinator). It also updates the one existing call to `iter_numbered_rows` for the new signature.
  - "No behavior change" in the message of `32909e28272` holds against `381cb084ddf`, by reading the code:
    - Sample sheets: the loop that moved into `read_data_rows` is the caller's loop unchanged (same `column_names_by_index` order, same `column_index < len(row)` test), so rows, key order and the names a short text row leaves out are the same.
    - Data fetch: `read_data_rows` leaves a short text row's names out and `_load_row_data` rebuilds each row over `column_names`, giving the parent's rows: every name present, in header order, None for a missing cell. An xlsx row is as wide as the last mapped column at this commit, so nothing is left out and the rebuild changes nothing.
    - The rebuild is keyed by name where the parent's loop was keyed by position. The two agree because fetch column names are unique: `column_titles_to_headers` numbers repeats of a type (`url`, `url_1`), and no title maps to `paired_or_unpaired_identifier` directly (`lib/galaxy/model/dataset_collections/rule_target_columns.py:179-191`).
    - Rows read, rows skipped and the error are untouched by this commit: `iter_numbered_rows` is still called with `max(column_names_by_index) + 1`, the value both callers passed before.
  </details>
- [x] Are the comments free of excess archeology? Yes, with one sentence in a test comment that describes the old behavior.
  <details>

  - `test/unit/app/tools/test_fetch_workbooks.py:442`: `Rows as wide as the sheet made this about 3.` This is the only added comment about the previous implementation.
  - The docstring on `ExcelReadOnlyWorkbook.iter_numbered_rows` (`lib/galaxy/model/dataset_collections/workbook_util.py:146-149`) speaks of openpyxl's `iter_rows` in the present tense. It describes the library, not earlier Galaxy code, and the branch only reworded it from the parent (`iter_rows` became `The worksheet's own iter_rows`, since Galaxy's method of that name is gone).
  - The comment above the fetch rebuild (`lib/galaxy/tools/fetch/workbooks.py:335`, `A line of a text workbook can be shorter than the header, the cells it lacks are empty.`) is the parent's comment moved with the code and describes the data, not history.
  - The other added comments describe the data shape (`MappedRow`, `workbook_util.py:106-107`) or the test setup.
  - The `read_data_rows` docstring (`workbook_util.py:450-464`) still describes what callers get: a text row shorter than a column leaves that name out and an empty Excel cell is None. The sample sheet caller returns those rows as they are; the fetch caller fills the names in afterwards.
  </details>
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? The one in the memory test says what the 1.5 bound separates; the openpyxl docstring explains why the reader uses the private `_cells`.
  <details>

  - Without `made this about 3`, 1.5 reads as an arbitrary number. The sentence could be reworded to drop the history (`a row as wide as the sheet gives about 3`), which is a wording choice and not a defect.
  - The `iter_rows` docstring keeps a later reader from replacing the `_cells` loop with the public openpyxl call, which would bring back the cost.
  </details>
