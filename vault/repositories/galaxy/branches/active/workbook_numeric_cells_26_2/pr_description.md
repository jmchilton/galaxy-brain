Fix Excel workbook imports failing when samples are named 1, 2, 3.

Numbering samples is normal in a lab, and Excel stores a cell holding `1` as a number. Galaxy's data fetch workbook expects text there, so the same table that imports as a TSV is refused as an `.xlsx`:

| URI | List Identifier |
| --- | --- |
| `https://example.org/a.fastq.gz` | 1 |
| `https://example.org/b.fastq.gz` | 2 |

| Uploaded as | Before | After |
| --- | --- | --- |
| `.tsv` | ✅ identifiers `"1"` and `"2"` | ✅ unchanged |
| `.xlsx` | ❌ `rows.0.list_identifiers: Input should be a valid string` | ✅ identifiers `"1"` and `"2"` |

The same happens for a name, a decimal, a date or a boolean in any column of a fetch workbook. This reads every such cell as the text a text file would have held. ***Only the workbooks that describe an import are read by this code, the fetch workbook and the sample sheet. Excel files uploaded as data are not.***

Sample sheet workbooks don't fail on a sample named `1`, but they hand back the number where a text file gives `"1"`, and their `int`, `float` and `boolean` columns disagree with text files in the other direction. The two kinds of file now give the same values:

| Excel cell | Column type | Before | After |
| --- | --- | --- | --- |
| `1` | element identifier | the number `1` | `"1"` |
| `7` | `string` | the number `7` | `"7"` |
| a date | `string` | ❌ parse error | `"2026-01-15"` |
| the text `3` | `int` | `"3"`, rejected later | `3` |
| `TRUE` | `int` or `float` | `True`, accepted as a number | `"TRUE"`, rejected by validation |
| the text `TRUE`, or `1` | `boolean` | `"TRUE"`, `1`, rejected later | `True` |

***Typed columns stay typed: an `int` column still gives integers, because the conversion is not done in the shared Excel reader.***

***A text file is read as before, with two fixes. A text workbook for an existing collection now gets typed values like any other sample sheet.*** It used to keep `3` in an `int` column as the text `"3"`, which is then rejected when the sample sheet is created. ***`NaN`, `inf` or an overflowing number such as `1e999` in a `float` column is now rejected by validation***, where it used to become an empty value without a message.

Last, the workbooks Galaxy generates now give their text columns the Text format, which is what tells a spreadsheet program to keep `001` as typed and not store the number 1. ***The read fix works on any `.xlsx` and doesn't depend on a new template. Leading zeros that Excel already dropped can't be restored: a cell typed as `001` in a sheet without that format arrives as `1`.***

***A sample named `0` is read as `"0"` in fetch workbooks and new sample sheets. Only as the first cell of a row does a `0` still end the sheet***, which is the identifier in a workbook for an existing collection. Which rows are read is decided before any cell is converted, and that is fixed by 🌿[`workbook_blank_rows_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2). The two are independent and merge in either order.

<details><summary>The text each kind of cell becomes</summary>

| Excel cell | Text |
| --- | --- |
| `1`, or `1.0` | `1` |
| `1.5` | `1.5` |
| a computed `1.2000000000000002` | `1.2`, the 15 digits Excel shows |
| a whole number stored as a float, such as `1E+15` | its digits, with no decimal point |
| `TRUE`, `FALSE` | `TRUE`, `FALSE`, as Excel shows them |
| a date | `2026-01-15` |
| a date with a time | `2026-01-15 13:30:00` |
| a duration of thirty hours | `30:00:00` |

How a number or date was formatted in the sheet is not kept, so a date shown as `1/15/2026` becomes `2026-01-15`.

</details>

<details><summary>Edges, and what is left as it was</summary>

- An empty cell is still `None` from an Excel file and `""` from a text file. An empty cell in an optional `int`, `float` or `boolean` column of a text file is still rejected when the collection is created, as on `release_26.2`.
- A boolean column of a text file still reads any text that isn't a true value as false. In an Excel file, text that is neither true nor false is left for validation to reject, as it was before.
- A column title that is a number, such as `2024`, used to raise an error. It is now read as the text `2024`, which is not a title Galaxy knows, so that column is ignored like any other unrecognized one.

</details>

<details><summary>Implementation</summary>

- `cell_value_to_text` in `workbook_util.py` is the one place a typed cell becomes text. Fetch workbooks apply it to every cell, since all their columns are text.
- `_match_rows_to_column_types` in `sample_sheet_workbook.py` replaces `_normalize_rows`. It walks each row once: a cell of a text column goes through `cell_value_to_text`, and a cell of a typed column through `_typed_column_value`. The second commit is that restructuring alone, with no change in behavior unless two column definitions share a name, where the last now wins.
- `format_column_as_text` sets the Text format on a template's column, not its cells, so the sheet's used range doesn't grow. Prefilled and unlocked cells carry their own style and are formatted one by one.

</details>

## Risks

Risks are small and mostly a two-way door, with one part that sticks: the text chosen for dates and booleans becomes element identifiers in users' histories.

<details><summary>Risk Details</summary>

- An Excel sheet with a date or boolean in an identifier or name column used to fail and now imports, as `2026-01-15` or `TRUE`. The converted text is what the import shows from then on, and nothing warns that it was a date.
- In a sample sheet, a number in a `string` column is now returned as text where it used to come back as a number. Anything that relied on the number changes.
- `TRUE` in an `int` or `float` column of an Excel sample sheet used to be accepted as 1 and is now rejected.
- Generated templates change: text columns carry the Text format. In such a column a typed formula stays literal text, and Excel may mark numbers as "stored as text". No spreadsheet program opened a generated template while this was developed; the format is asserted on the written workbook only. If a program ignores a column-level format, the result is today's behavior.
- A text workbook for an existing collection now returns numbers and booleans in typed columns where it returned text.
- A text file with `NaN` in an optional `float` column used to load with an empty value and is now rejected when the collection is created.
- This is a release branch. Each part makes an Excel file give what the same sheet gives as a text file; nothing is added to the API or the file formats. The parsers changed here are the ones 🌿`workbook_blank_rows_26_2` also changes, in different functions.

</details>

<details><summary>Risk Review Advice</summary>

Read `cell_value_to_text` and decide whether these are the text forms Galaxy should keep, dates above all. Then read `_typed_column_value` against the old `_normalize_rows`: for a text file it must give what the old code gave, and the baseline tests in the first commit plus the refactor in the second are there to show that.

Before merging, open one generated fetch template and one sample sheet template in Excel, LibreOffice and Google Sheets and type `001` into an identifier cell.

</details>

## Context

Lands alongside 🌿[`workbook_blank_rows_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2), which decides which rows of a workbook are read, including a row whose first cell is `0`; this decides what each cell's value becomes. They are independent PRs on `release_26.2` and merge in either order. 🌿[`workbook_wide_sheets_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2) follows that branch and is unaffected by this one. Alternative kept on 🌿[`workbook_numeric_cells_26_2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2_alt_original_scope) - text columns only, without making typed sample sheet columns agree and without the template format. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>One PR, no split. It suggests one further one-line change that is <b>not</b> in this PR.</summary>

Fifteen scopes were considered. The evaluation recommends also reading an empty optional `int`, `float` or `boolean` cell of a text file as empty. Today such a cell is `""` and is rejected when the collection is created, while the same cell of an Excel file is `None` and accepted. That predates this change and isn't made worse by it, so it is left out here. The template format was considered for a PR of its own and kept, because it is the only thing that preserves `001` in Galaxy's own template.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_numeric_cells_26_2/scope_evaluation/). Run via Claude Fable 5.2.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>One structural problem, fixed: sample sheet rows were matched to their column types in two passes joined by a flag.</summary>

They are now read in one pass, one cell at a time, and the "is this a text column" rule that three places spelled out has one name. Five smaller comments were left: three need the row loops that 🌿`workbook_blank_rows_26_2` changes, and two were judged not worth it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_numeric_cells_26_2/thermo_nuclear_review/). Run via Claude Fable 5.2.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Every new test outside the baseline commit fails on <code>release_26.2</code> at its assertion or on the reported error.</summary>

The tests build real workbooks and call the public parse functions, with no mocks. One test that called a helper directly was rewritten to go through a workbook, and one duplicate case was dropped. The seven tests that pass without the fix are in a leading baseline commit that passes on its own.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_numeric_cells_26_2/test_challenges_debrief/). Run via Claude Fable 5.2.

</details>

### ✅ Second Frontier Model Review

<details><summary>Eight findings: two fixed, two fixed by the blank-rows branch, four left with reasons.</summary>

Fixed: a whole number Excel stored as a float is an integer in an `int` column, and prefilled number and boolean cells of a template keep the General format. The two findings about a `0` in the first cell of a row ending the sheet are in the row loops and are fixed by 🌿`workbook_blank_rows_26_2`. Left: Excel boolean text is read more strictly than a text file's, which is deliberate; the URI validation of sample sheet templates references one cell for every prefix column, which is older than this change; two column definitions sharing a name; a duplicated test helper. The reviewer read the diff and source it was given and ran nothing.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_numeric_cells_26_2/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>The restructuring of <code>_normalize_rows</code> is its own commit, right after the baseline tests, with no change in behavior.</summary>

That commit gives the same rows and the same errors as `release_26.2` for CSV, TSV and Excel sheets over ten columns covering every column type. It differs only when two column definitions share a name, where the last now wins.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_numeric_cells_26_2/baseline_refactor/). Run via Claude Fable 5.2.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All items pass.</summary>

- [x] What does the user see when it fails? Parsing no longer fails on a typed Excel cell; a cell left for validation loads as it is and is rejected when the collection is created, e.g. `2026-01-15 was not an integer as expected`.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they write real `.xlsx` and text workbooks and assert the rows the public parse functions return, without mocks.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit, `dbc9cb5f173`, is tests only and holds all seven tests in the diff that hold on `release_26.2`.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One docstring says the looser boolean reading of text files is kept so sheets that load keep loading, which stops a later reader aligning it with the stricter Excel reader.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_numeric_cells_26_2/pr_checklist/). Run via Claude Fable 5.2 at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

- `test/unit/app/tools/test_fetch_workbooks.py` parses real `.xlsx` files whose identifier, name and title cells hold numbers, decimals, dates, booleans, durations and whole numbers stored as floats, including a sample named `0` between other rows, and checks the Text format of the generated template.
- `test/unit/data/dataset_collections/test_sample_sheet_workbook.py` does the same for sample sheets, for text columns and for `int`, `float` and `boolean` columns, for new sheets and for an existing collection, and checks the Text format of generated workbooks including prefilled and unlocked cells.
- `lib/galaxy_test/api/test_tools.py::test_fetch_workbook_parse_xlsx_numeric_identifiers` posts the table above to the parse API.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
