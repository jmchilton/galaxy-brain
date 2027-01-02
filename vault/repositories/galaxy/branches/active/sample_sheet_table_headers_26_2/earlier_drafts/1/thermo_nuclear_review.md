Run via Claude Opus 5.6.

# Structural review

Both sides of the change answered one question several times. Now each side answers it once and keeps the answer. Behaviour is the same: the old and the new code gave the same result for 300,000 generated tables in the client and for 40,000 in the parser.

## What changed

| Commit | Change | Why |
| --- | --- | --- |
| `4c8dd75ce2b` | The workbook keeps whether it has a header row. `_load_sheet` loads it, finds this out and checks the first row, for both parser functions | Four functions asked `_has_header_row`, and a flag went into `read_data_rows`. Reading titles and rows has no special case anymore. `_read_extra_column_headers` and `_load_row_data` are as they were before the branch |
| `4c8dd75ce2b` | The checks of the first row work on the sheet's columns | They got lists of titles, a count and a flag that had to match each other |
| `e2986ebe72b` | `readSampleSheetTable` replaces `isCommaSeparatedTable`, `sampleSheetTableKind`, `tableToBase64Tsv` and `textToBase64`. It returns a sheet for the parser, rows, or links to pair, each with what is needed to go on | The caller had to ask two functions in the right order, and then pick the encoding that fits. The file now exports two functions instead of five |
| `e2986ebe72b` | The wizard passes only the text of the table | It passed the text and its rows, which are the same table twice. The cells are now split once for reading and sending |
| `e2986ebe72b` | The wizard asks for a workbook, rows or links to pair | It combined the kind of table, two flags and the source. Pasted tables and datasets share one branch now |
| `d27efbb5b33` | The wizard names the rows, not `useSampleSheetTable` | `sample_sheet_unique_identifiers_25_1` changes how rows are named. Git shows a conflict there, instead of a call that no longer fits |

Three new test cases check that the sheet stays as it is when the run form passes equal column definitions again. The new code would reset it without a guard, and the tests fail if I take that out.

## What didn't change, and why

- **The rule for a link is on both sides.** The client must know it to leave plain lists of links alone, without a request. The server must check every table. Both places now name each other.
- **The titles of the first columns are on both sides** too. This was so before the branch.
- **`has_header_row` is set after the workbook is loaded.** Only the sample sheet parser can tell, as it knows whether the sheet has links. It is set in one place, before anything reads the workbook.
- **Three additions to the `ReadOnlyWorkbook` protocol stay:** `first_row_number`, `first_row_cells` and `iter_values_from_column`. `iter_numbered_rows` can't replace them, as it leaves out Excel rows that are empty in the columns asked for. `column_titles` can't either, as it stops at the first empty title of an Excel file.
- **`PasteData.vue` and `SelectDataset.vue` still split the text** for their warning about rows of different lengths. `BuildFileSetWizard.vue` needs their rows.
- **The notice in `SampleSheetGrid.vue` stays in the template.** It is used once, and `workbook_header_words_26_2` changes the same lines.

## Merging

I compared trial merges before and after.

| Branch | Conflicts |
| --- | --- |
| `workbook_header_words_26_2` | Same as before, one file. The merged parser passes its 96 unit tests |
| `fetch_import_failures_26_2` | Same as before, one place |
| `sample_sheet_unique_identifiers_25_1` | One more place in `SampleSheetWizard.vue`, where the rows are named. To solve it, pass `linksPerRow.value` there |

## Checks

The unit tests of both parsers (175) and the client tests (100) pass, as do eslint, black, ruff and mypy for the parser. I didn't run `vue-tsc` or browser tests.

<details><summary>The review</summary>

### Blockers, all fixed

1. **The header question was asked again and again.** `_has_header_row` was called by the check, the extra columns, the rows and the notice, and each call built the titles and read the first row again. The answer is a fact about the workbook, so the workbook should hold it.
2. **Parallel lists in the check.** `_check_header_row(texts, titles, num_freely_titled, has_links)` got four values that all follow from the sheet's columns. `_link_titles` was a list of titles that served as a yes or no in two of its three uses.
3. **Two decisions on one table in the client.** `isCommaSeparatedTable` and `sampleSheetTableKind` both decided whether the parser gets the table. `useSampleSheetTable` had to call them in the right order, and then ask the first one again to choose the encoding.
4. **The same table twice in the source object.** `{ rows, text }` allowed rows that don't belong to the text. The parser got the text, the wizard used the rows.
5. **The wizard rebuilt the result from parts.** `isSheetTable && sheetTableWorkbook`, `!isSheetTable || sheetTableWorkbook` and `tableKind === "files"` were three views on one answer, and `pasteData` had to match it.

### Smaller points, fixed

- `column_titles()` of a text file returned the first sample if there was no header row, and the caller had to know.
- The long condition for rows of pairs in `sampleSheetTableKind` is its own function with a name.

### Looked at and fine

- **File sizes:** the largest file has about 800 lines. The wizard is shorter than before the branch.
- **`_help_configuration`:** shared by writing the template and by ignoring its instructions, so they can't differ.
- **`MissingHeaderRow` as a field of the answer:** a typed fact is better than an entry in the log that the form must search for.
- **`MAX_WORKBOOK_SIZE`:** one limit for uploads, pasted tables and datasets.
- **`useSampleSheetTable`:** the debounce and the request counter came from the wizard, and are in the right place now.

</details>
