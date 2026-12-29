# Normal review of the first implementation

The review found no correctness problems at `0d9a0a0a691`. I acted on four of its six points, which gave head `428b02e6664`.

Acted on:

- Removed `iter_rows` from the reader protocol and both readers. The text reader now has its own `iter_numbered_rows`.
- Moved the two cell-count tests into the baseline commit, since they pass on the parent.
- Dropped `test_read_data_rows_keeps_only_the_requested_columns_of_a_wide_sheet`, which the reader test already covers.
- Reworded the `MappedRow` comment to cover both readers.

Not acted on:

- An empty `column_indexes` gives no rows from either reader, where the parent raised at the call site. Neither caller can pass one: fetch requires a URI column and a sample sheet always has prefix columns.
- `Mapping[int, Any]` instead of a `dict` alias. Optional, and two callers do not need it.

## Details

Reviewed `d19f6b3acf9..0d9a0a0a691` read-only.

1. **Low: `iter_rows` no longer earns its place on the protocol.** `ExcelReadOnlyWorkbook.iter_rows` has no caller in `lib` or `test`, and it is the method that caused the original problem on `release_26.2`. The protocol's `iter_rows` only served the text reader through the default `iter_numbered_rows`.
2. **Low: the two cell-count tests are baseline tests in the fix commit.** They guard against going back to openpyxl's `iter_rows`, which the parent already stopped using.
3. **Low: only the reader-shape tests guard row width, and one is mostly redundant.** `test_readers_give_only_the_requested_columns_of_a_wide_sheet` fails if either reader returns unmapped columns. Nothing at `parse()` level can notice width, because the output is the same either way. A reader that builds a wide structure and narrows it is not caught; the text reader does this for one row at a time.
4. **Nit: the `MappedRow` comment described only the text reader.** The Excel reader returns every requested key, with `None` for an empty cell.
5. **Where cost still follows sheet width:**
   - The text reader parses each full line, one row at a time.
   - `read_column_header_titles` creates one cell per title.
   - Header inference runs once per title.
   - openpyxl loads every filled cell before Galaxy reads any.
   - The Excel reader walks every filled cell once.
6. **Nit: an empty `column_indexes` behaved differently per reader.** The text reader raised from `max()`, the Excel reader gave nothing.

Checked and found fine:

- 9,000 generated cases gave identical rows and errors on this branch and the parent, across both parsers in xlsx, tsv and csv. About two thirds of the text cases were rejected at delimiter detection on both sides, so roughly 2,000 text cases reached the readers.
- Rows with values only in unmapped columns, an empty identifying set, duplicate indexes and passing `dict.keys()` all match the parent.
- `tracemalloc` peak during parse, this branch against the parent:

| Sheet | This branch | Parent |
|---|---|---|
| xlsx fetch, 16,000 columns, 2,000 rows | 17 MB | 266 MB |
| xlsx sample sheet, 16,000 columns, 2,000 rows | 17 MB | 269 MB |
| tsv fetch, 2,000 columns, 2,000 rows | 24 MB | 49 MB |
| tsv sample sheet, 2,000 columns, 2,000 rows | 25 MB | 49 MB |

One aside outside this diff and the same on both commits: some fetch header combinations make `parse()` raise a bare `AssertionError` or a pydantic `ValidationError` instead of a `RequestParameterInvalidException`.
