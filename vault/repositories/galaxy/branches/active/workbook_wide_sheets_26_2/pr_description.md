Importing a small but very wide spreadsheet can use gigabytes of memory, because Galaxy holds every row at the full width of the sheet, including columns it ignores. `release_26.2` already has this problem. The blank rows fix reduces it for most sheets, but it also reads rows that `release_26.2` never reached, so a wide sheet with an early blank row can now use more. With this PR, memory follows the filled cells in the columns Galaxy reads.

This is stacked on 🌿[`workbook_blank_rows_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2) only because both change the same row-reading code.

Each sheet below has two columns Galaxy reads, at either end of a wide and otherwise empty sheet:

| Sheet (one filled cell per row) | `.xlsx` size | `release_26.2` | with the blank rows fix | with this PR | two-cell sheet |
| --- | --- | --- | --- | --- | --- |
| 2,000 columns, 5,000 rows | 56 KB | 24.7 s, 2,558 MB | 0.8 s, 349 MB | 0.1 s, 273 MB | 268 MB |
| 16,000 columns, 2,000 rows | 100 KB | out of memory at a 4 GB limit | 2.6 s, 532 MB | 0.6 s, 288 MB | 268 MB |
| 16,000 columns, 20,000 rows | 246 KB | not run | 22.8 s, 2,737 MB | 1.0 s, 297 MB | 268 MB |
| Same, with row 2 blank | 246 KB | 1.0 s, 293 MB, **imports no rows** | 23.3 s, 2,734 MB | 1.0 s, 295 MB | 268 MB |

Time and peak memory of one `parse()` call for data fetch, measured as the peak resident memory of the whole Python process. The last column is what the process costs for a sheet with two cells, so it is the floor. The sample sheet parser shows the same shape: 2,669 MB to 231 MB for the 20,000 row sheet without the blank row, against a floor of 191 MB.

***The blank rows fix this is stacked on stops openpyxl creating a cell for every empty position, but it still holds a tuple as wide as the sheet for every row, so its cost grows with rows times columns. This PR removes that.*** After it, memory follows the filled cells in the columns Galaxy reads.

***Nothing about what is parsed changes, and no sheet that loads today is rejected: there is no new limit on columns.*** Accepted workbooks give the same rows and rejected ones the same errors, in both the data fetch and sample sheet parsers. The tests cover `.xlsx` and `.tsv`; `.csv` goes through the same reader as `.tsv`.

***A sheet that is wide and filled in is not helped.*** openpyxl still loads every filled cell before Galaxy reads any, so the cost of such a file follows its size as it did before. That is a different change, and not one for a release branch.

<details><summary>How it works</summary>

Three commits:

1. **Baseline tests** that pass before the change: the rows and errors both parsers give for sheets with recognized columns either side of 60 unrecognized ones, a text line shorter than its header, and that parsing an `.xlsx` creates no cells for empty positions.
2. **A refactor with no behavior change.** Both parsers turned each row tuple into a dict by column name with the same loop. `read_data_rows` now takes the column names by position and returns those dicts. Data fetch still gives every row all of its columns, with `None` where a text line is shorter than the header.
3. **The fix.** The two readers' `iter_numbered_rows` takes the positions of the columns to read instead of a column count, and gives each row as a mapping holding only those. `iter_rows` is removed from the reader protocol and both readers: nothing called the Excel one any more, and the text one only served `iter_numbered_rows`.

What still follows sheet width, and why it is left alone:

- The header row costs one cell and one title check per column, about 20 MB at 16,000 columns. Every title has to be looked at once to know whether Galaxy recognizes it.
- The text reader parses each whole line, one line at a time. Python's `csv` module returns whole rows.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). It changes how two internal readers hand rows to their two callers, and no API, stored data or message.

<details><summary>Risk Review Advice</summary>

The thing to check is that no workbook parses differently. Look at `read_data_rows` and the two `iter_numbered_rows` in `lib/galaxy/model/dataset_collections/workbook_util.py`: a text line shorter than the header must still give `None` for the cells it lacks in data fetch and leave those columns out in a sample sheet, and an empty Excel cell must still be `None`. The Excel reader still reads openpyxl's private `Worksheet._cells`, as the blank rows fix does; this PR narrows that loop and adds no new use of it.

</details>

## Context

Part of a set of three fixes to workbook import on `release_26.2`. This one is stacked on 🌿[`workbook_blank_rows_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2), which makes import skip blank rows instead of stopping at the first one and rewrote the readers changed here, so that one lands first and this follows it. 🌿[`workbook_numeric_cells_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2), which reads number, date and boolean cells as text in text columns, is independent and merges cleanly with both in either order. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as implemented, out of nine considered.</summary>

Wider scopes weighed and declined: making the header row cost follow mapped columns (saves about 20 MB and conflicts with the numeric cells branch), stopping openpyxl loading every filled cell (a different reader design), a limit on columns (rejects sheets that load today), and narrowing text lines as they are parsed. Narrower ones declined: keeping rows by position, and fixing the data fetch parser only. One unrelated bug was recorded as a follow-up: some data fetch header combinations raise an `AssertionError` or a pydantic `ValidationError` instead of a request error.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_wide_sheets_26_2/scope_evaluation/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Three of five points taken; the main one moved a loop duplicated in both parsers into <code>read_data_rows</code>.</summary>

`read_data_rows` returns rows by column name, the Excel reader works in one column numbering instead of two, and an import moved into the one helper that uses it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_wide_sheets_26_2/thermo_nuclear_review/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>A test of the reader's shape was replaced by tests at <code>parse()</code> level, later superseded by the memory test.</summary>

The baseline parse tests and the two cell-count tests were kept. Mutating the readers back to whole rows, or the Excel reader back to openpyxl's `iter_rows`, fails tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_wide_sheets_26_2/test_challenges_debrief/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>No defects; two findings, both acted on.</summary>

The tests could not see a reader that builds wide rows and narrows them, so a memory test was added. Two sample sheet tests built their workbooks inline and differently, so they now share a helper.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_wide_sheets_26_2/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>One refactor commit was split out ahead of the fix.</summary>

`read_data_rows` naming the values of each row became its own commit with no behavior change, so the fix commit only changes how rows are read in `workbook_util.py`.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_wide_sheets_26_2/baseline_refactor/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All items pass.</summary>

- [x] What does the user see when it fails? The same errors as before: this changes no message, only how much memory a wide sheet takes to parse.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Mostly: seven of the nine new test cases go through `parse` and `parse_workbook` and assert rows, errors or peak memory; two count openpyxl's private `_cells`.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes: the first commit touches only the two test files.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One in the memory test says what its 1.5 bound separates.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_wide_sheets_26_2/pr_checklist/). Run via claude-fable-5-2 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

- `test_parse_memory_does_not_follow_the_width_of_a_mostly_empty_xlsx_sheet` in `test/unit/app/tools/test_fetch_workbooks.py` compares the `tracemalloc` peak of parsing a 300 column sheet with a 10 column one of the same 1,500 rows and allows a ratio of 1.5. The ratio is 1.04 with this PR and 3.24 without it.
- The baseline tests in that file and in `test/unit/data/dataset_collections/test_sample_sheet_workbook.py` pin the rows and errors for wide sheets in `.xlsx` and `.tsv`, and pass before and after.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
