Fix workbook import silently dropping every row after the first blank row.

Some real sample sheets use blank rows to separate groups of samples. [nf-core/oncoanalyser's example sheet](https://github.com/nf-core/oncoanalyser/blob/20362dbcb24f8625e3266c3da0a811a3795e1c69/assets/samplesheet.csv) does: put its eight samples in a fetch workbook today and Galaxy imports one and says nothing about the other seven. With this PR it imports all eight. The same thing in a smaller sheet:

| | URI | List Identifier |
| --- | --- | --- |
| 2 | `https://example.org/a.fastq.gz` | a |
| 3 | | |
| 4 | `https://example.org/b.fastq.gz` | b |
| 5 | `https://example.org/c.fastq.gz` | c |

| Sheet, as `.xlsx` or `.tsv` | `release_26.2` | This PR |
| --- | --- | --- |
| Three samples | ✅ 3 rows | ✅ 3 rows |
| Three samples, a blank row after the first (above) | ❌ 1 row, no message | ✅ 3 rows |
| Three samples, the second has an identifier but no link | ❌ 1 row, no message | ✅ Rejected: `Row 3 has values but nothing in the "URI" column. Fill in that column or clear the other cells.` |

***jmchilton the human didn't get this logic right the first time.*** Both of his parsers treated the first blank row as the end of the sheet. Widely used table readers skip empty lines by default: R's [`read.table`](https://stat.ethz.ch/R-manual/R-devel/library/utils/html/read.table.html) has `blank.lines.skip = TRUE`, and Python's [`csv.DictReader`](https://github.com/python/cpython/blob/v3.14.0/Lib/csv.py#L180-L184) passes over them.

Both parsers stopped reading at the first row whose link (fetch workbooks) or first cell (sample sheets) was empty, so anything below it was lost. They now share one row reader: a blank row is skipped wherever it is, and a row that names a dataset but has no link is reported by its row number in the sheet, up to ten rows in one message.

***A sheet that used to import part of its rows without complaint can now be rejected, and that is the point: the alternative was samples missing from the history with no sign of it.*** It has a cost when the text below the data isn't a sample. The [SG-NEx sample table](https://github.com/GoekeLab/sg-nex-data/blob/32f0a75d7c25d5ba0334a0e621bfe55fd9a27cd7/docs/samples.tsv) ends with six blank rows and a footnote in its name column. With that column as the identifier, `release_26.2` imports all 113 samples, and this PR rejects the sheet and names row 121 until the footnote is removed. The parser can't tell a footnote from a sample with a missing link, so it asks.

The data import wizard already shows a failed parse's message. The sample sheet wizard only logged it to the console and moved on to an empty sheet, so it now shows the message too and stays on the upload step.

***Columns a user adds for extra metadata never make a row incomplete.*** A fetch workbook row holding nothing but metadata, such as a genome with no link and no identifier, is still skipped without a message, and so is a sample sheet row with values only in columns the sheet doesn't define. Generated workbooks carry their instructions beside the data, under any metadata columns a user adds, and counting those cells would turn leftover instruction text into errors.

***This decides which rows are read, not what their cells hold.*** `0` and `False` count as values here, but numbers, dates and booleans typed into text columns are converted in 🌿[`workbook_numeric_cells_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2).

<details><summary>What counts as blank, and two text workbook failures fixed on the way</summary>

- An empty cell is `None` or a string of only whitespace.
- For a fetch workbook the identifying columns are the URI, FTP path, identifier and collection name columns, plus the name when the workbook isn't for a collection. For a sample sheet they are the sheet's own columns, not the extra ones.
- An empty line in a text sample sheet raised `IndexError`. It is now a blank row.
- A line of only spaces in a text workbook made delimiter detection fail. Blank lines are now left out of the sample the delimiter is detected from.
- A line of a text fetch workbook with fewer cells than the header gave a row the data import wizard couldn't show, and raised `KeyError` in a paired workbook. Its missing cells are now read as empty.

</details>

<details><summary>How Excel rows are read past a blank row without walking the whole sheet</summary>

Stopping at the first blank row was also what kept a sheet with a formatted cell far below its data cheap to read. openpyxl's `iter_rows` visits every row up to the last formatted one and creates a cell for each position on the way.

The Excel reader's new `iter_numbered_rows` reads the cells the worksheet already holds and yields only the rows with a value, each with its sheet row number. It reads openpyxl's private `Worksheet._cells` to do that; no public API gives the existing cells of a normally loaded workbook. A sample 100,000 rows below the rest is read in a test, and the rows between are never visited.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). No API schema changes; the parse routes return more rows, or a 400 with a message where they returned fewer rows.

<details><summary>Risk Details</summary>

- A sheet with identifiers filled in below the last link, such as a prefilled sample list or a footnote in that column, used to import the rows that had links. It is now rejected until those rows are completed or cleared.
- Anything typed in the link column below a blank row is now read as a row and reaches the wizard's preview. It used to be ignored. In an Excel fetch workbook a `0` there used to end the sheet and now fails validation of the response, as any other number in that column already did; the numeric cells branch reads such cells as text.
- A line of a text fetch workbook with fewer cells than the header used to give a row without those columns, which the data import wizard can't show, and in a paired workbook it raised `KeyError`. Such a line is now reached below a blank line too, so its missing cells are read as `None`, as empty Excel cells are. Sample sheet rows are unchanged: a short line still leaves its missing columns out.

</details>

<details><summary>Risk Review Advice</summary>

`ExcelReadOnlyWorkbook.iter_numbered_rows` in `workbook_util.py` depends on `Worksheet._cells`, which openpyxl's own `iter_rows`, `max_row` and `cell()` are built on. Galaxy pins `openpyxl==3.1.5`, but the package requirement allows later versions, so a future openpyxl could break it and the unit tests would catch that. The alternative branch below avoids the attribute if that isn't acceptable on a release branch.

`IDENTIFYING_COLUMN_TYPES` in `lib/galaxy/tools/fetch/workbooks.py` decides which fetch columns can make a row incomplete. A column type missing from it means rows holding only that column are skipped silently.

</details>

## Context

🌿[`workbook_wide_sheets_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2) is stacked on this branch and follows it, changing the readers added here so parsing memory doesn't grow with sheet width. 🌿[`workbook_numeric_cells_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2) converts cell values, is independent and merges cleanly with this in either order. Alternative kept on 🌿[`workbook_blank_rows_26_2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2_alt_original_scope) - it leaves the workbook readers untouched and uses no private openpyxl attribute, but stops reading after 1000 surplus blank rows, so a sample below such a gap is still dropped silently. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as implemented.</summary>

Twelve scopes were weighed. The first evaluation widened the branch so that data below a long gap is no longer lost. The one remaining silent skip, a row holding only added metadata, is better reported after the numeric cells branch lands, since it edits the same lines and nothing in the client shows the parse log yet.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_blank_rows_26_2/scope_evaluation/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Passes the approval bar; one of six findings acted on.</summary>

`read_data_rows` now checks the required cell first, which removed a precondition between two of its arguments that the signature couldn't express. Declined: collapsing `iter_rows` and `iter_numbered_rows` into one method, moving `IDENTIFYING_COLUMN_TYPES` beside the rule target vocabulary and sharing two small test helpers, all of which would conflict with the numeric cells branch, and building Excel rows as lists.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_blank_rows_26_2/thermo_nuclear_review/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Two tests added; four mutations of the fix each fail exactly one test.</summary>

Every test goes through the public parse functions with a real xlsx or text workbook, with no mocks. Added: the row numbers in the error agree between xlsx and tsv when a blank row comes first, and a row holding only `0` and `FALSE` is rejected instead of skipped. Not covered: the Excel reader sorting its rows, which needs a workbook with hand-written XML, and a required column that isn't the sheet's first.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_blank_rows_26_2/test_challenges_debrief/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three findings; one fixed, one a recorded trade-off, one declined.</summary>

Fixed: a line of only spaces in a text workbook broke delimiter detection. Trade-off: rows holding only added metadata are skipped silently, as described above. Declined: two small test helpers duplicated across the two test files. The model reviewed a pasted diff and could not run the tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_blank_rows_26_2/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring of the base branch was warranted.</summary>

Four candidates were weighed. The new reader method and the delimiter sample change both alter behavior, so neither can go ahead of the fix as a refactor, and the fix replaces the loops a preparatory commit would rewire.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_blank_rows_26_2/baseline_refactor/). Run via Fable 5.2 (claude-fable-5-2) at low effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All items pass.</summary>

- [x] What does the user see when it fails? An alert naming the rows to fix, in both wizards and on the sample sheet grid; for a number in an Excel fetch workbook's URI column, only a generic server error.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the Python tests parse real xlsx and text workbooks through the public parse functions, without mocks.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit changes only tests and passes without the fix.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_blank_rows_26_2/pr_checklist/). Run via claude-opus-5-6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

- `test/unit/app/tools/test_fetch_workbooks.py` covers the fetch parser with xlsx and tsv workbooks: blank rows between samples, rows with an identifier but no link, the row numbers reported, generated workbooks filled in beside their instructions, and a row far below the rest.
- `test/unit/data/dataset_collections/test_sample_sheet_workbook.py` covers the same for sample sheets, with and without a collection.
- `client/src/components/Collections/SampleSheetWizard.test.ts` covers the sample sheet wizard showing a rejected workbook's message and staying on the upload step.
- The first commit holds tests for what already worked, and they pass on `release_26.2`. The other Python tests fail there, as does the wizard test for a rejected workbook.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
