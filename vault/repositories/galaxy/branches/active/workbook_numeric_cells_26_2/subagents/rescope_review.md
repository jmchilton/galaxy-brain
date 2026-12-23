# Review of the re-scope

The review of the expansion found no blocking or security problems. I acted on its two medium findings and two of its low ones in `01de80058b3` and `ddc4699c877`: the Text format now reaches prefilled and unlocked template cells, text files read boolean cells as they did before the branch, a 1 or 0 in an Excel boolean column is documented and tested, and the docstrings no longer overstate what agrees between Excel and text files.

Not acted on:

- **Empty cells differ between Excel and text files.** An empty optional number cell is `None` from Excel and passes validation, and `""` from TSV and fails. This predates the branch. Making them agree changes what text files accept, which needs a decision.
- **`nan` and `inf` as text in a float column convert.** Text files already did this; Excel text now does too. `float("nan")` passes validation and serializes as `null`.
- **Whether spreadsheet programs honour the column format.** `soffice` is not on this host, so nothing was opened in Excel, LibreOffice or Google Sheets. The written XML carries the style; how each program treats later typing is unverified.

## Details

### 1. Medium: Text format did not reach pre-existing cells

A column style applies only to cells with no record of their own. In the existing-collection template every unlocked cell has its own style, so the editable cells in text columns were General. In a seeded URI template the prefilled URI and identifier cells were General, so changing a prefilled identifier to `001` would still give 1. Verified in the written XML.

Fixed: `format_cell_as_text` is applied to prefilled cells and to unlocked cells in text columns. Two tests cover the seeded and existing-collection templates.

### 2. Medium: required boolean cells that used to load as false failed at submit

My first version of the expansion left any boolean text that was neither true nor false as text, for text files too. The reviewer ran 46 inputs against both versions. An empty required boolean cell, `f`, `n`, ` false ` and `none` used to load as false and would now fail when the collection is created, with a message that names no row or column. The wizard's pasted-table path uses the same parser.

Fixed by restoring the text-file behavior exactly. Only text in an Excel boolean column is strict, and it strips whitespace. Unrecognized text there stayed text before the branch as well, so nothing that loaded now fails.

### 3. Low: "same values from Excel as from text files" does not hold for empty cells

See above. The commit title and the `_match_rows_to_column_types` docstring now say so.

### 4. Low: Excel 1 and 0 in a boolean column become true and false

They used to fail validation. They now match the same cell of a text file. Documented in `_text_columns_to_text` and tested; 2 stays text and fails.

### 5. Low: `nan` and `inf` as Excel text in a float column convert

Left as is.

### 6. Nit: stale docstring on `_normalize_rows`

Fixed.

### Checked and found fine

- int, float and string columns of text files give identical values before and after the expansion for all inputs tried.
- Apart from empty cells, every string cell gave the same result from xlsx as from TSV.
- openpyxl writes `<col ... style="1">` with `numFmtId="49"`; it survives a reload as `@`.
- `<dimension>` and row counts are unchanged for six templates, so the used range does not grow.
- Every fetch column, every sample sheet prefix column and the `string` and `element_identifier` columns are Text; `int`, `float` and `boolean` columns stay General; instructions and the extra metadata sheet are untouched.
- Data validation ranges and formulas are unchanged, and sheet protection is unchanged.
- The baseline commit passes on its own with no `lib` change.
- Not from this branch: the sample sheet URI validation formula references `E2` for every prefix column.
