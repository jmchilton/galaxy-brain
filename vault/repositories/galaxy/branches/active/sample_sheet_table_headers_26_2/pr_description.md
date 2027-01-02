Fix sample sheets that store swapped or incomplete values without a message - Galaxy didn't notice that an uploaded table had its columns in another order, or had no header row.

A sample sheet is a collection with a table: each sample has a file and values such as its condition. This workflow's sheet has the columns `Condition` and `Batch`, and a user uploads a table that has them the other way round:

| URI | Element identifier | Batch | Condition |
| --- | --- | --- | --- |
| `https://example.org/wt_1.txt` | wt_1 | monday | wt |
| `https://example.org/wt_2.txt` | wt_2 | friday | wt |
| `https://example.org/mut_1.txt` | mut_1 | monday | mut |

**Before,** Galaxy stored this, and said "Sample sheet collection successfully created!":

| Element identifier | Condition | Batch |
| --- | --- | --- |
| wt_1 | ❌ monday | ❌ wt |
| wt_2 | ❌ friday | ❌ wt |
| mut_1 | ❌ monday | ❌ mut |

A workflow that compares conditions then compares the days.

**Now** the upload is refused, and the message names the column and the right order:

![The form refuses the uploaded table: column 3 of the header row is "Batch", expected "Condition"](screenshots/sample_sheet_upload_other_columns.png)

It's enough to move a column in Galaxy's own template, the Excel file that the form offers to fill in. Other tables lost samples or values, also without a message. The form takes a table as an uploaded file, as pasted text or from a dataset in the history. All of them follow one rule now:

| Table | Before | Now |
| --- | --- | --- |
| Uploaded, columns in another order | ❌ values swapped | ✅ refused with a message |
| Uploaded, no header row | ❌ first sample missing | ✅ all samples |
| Pasted, no header row | ❌ values replaced by defaults, such as empty text or 0 | ✅ all values |
| Dataset, no header row | ❌ values replaced by defaults, such as empty text or 0 | ✅ all values |
| Dataset, with a header row | ❌ the same, and the header becomes a sample | ✅ all values |

***Without a header row, Galaxy can't check the order of the columns.*** It reads them in the sheet's order and asks the user to look, before anything is imported:

![The sheet with all three samples, and a message that says in which order the columns were read](screenshots/sample_sheet_table_without_header_row.png)

***Some tables that import correctly today are refused now.*** The message says what to change. This affects uploads, in the form and through the API:

- a table with another title for one of the sheet's own columns, such as `Group` for `Condition`,
- a table that lacks the last columns, even optional ones. So if a column is added at the end of a workflow's sheet, ***templates that were downloaded before are refused.***

The link and identifier columns can still have any title, and capitals don't matter. Pasted tables have had this rule since 🔀 #25257. Sample sheets that are already stored aren't checked or changed.

***The rule-based import reads some text files differently too,*** because it uses the same code to find the separator and the first row. These files were refused or read wrongly before:

| Text file | Before | Now |
| --- | --- | --- |
| Tabs, and the same number of commas in every line | ❌ split at the commas | ✅ split at the tabs |
| Rows with fewer cells than the first one | ❌ usually refused | ✅ read |
| Blank rows above the header | ❌ refused | ✅ read |

***The header rule doesn't apply to the rule-based import,*** because it has no fixed columns.

<details><summary>Limits</summary>

- **Commas without a header row:** in a pasted table or a dataset, they stay part of the link, because links can have commas. If there are spaces too, the table is cut at the spaces, as before, and the sheet shows wrong values. The help above the text box says to use tabs. Uploads can have commas either way, but without a header row all rows need equally many.
- **Swapped forward and reverse links** aren't noticed, because their titles are free.
- **Cells beyond the sheet's columns** can't be identified without a header row. They aren't used, and the form says so.
- **Rows that are longer than the header row** are read in files with tabs, which were mostly refused before. The cells without a title are left out, without a message. In files with commas or semicolons, such rows are refused, as the separator may be wrong.
- **A pasted header row that is separated by spaces** is refused if one of its titles has a comma.
- **Tables above 10 MB** are refused when pasted or taken from a dataset, as uploads already were.

</details>

<details><summary>How it works</summary>

- **One parser for all sources.** Pasted tables and datasets with a header row, or with values for the sheet's own columns, go to the parser of uploaded tables. It now makes the check that the browser made for pasted tables. Lists of links, and links that have to be paired, work as before. (`sample_sheet_workbook.py`, `sampleSheetTable.ts`, `useSampleSheetTable.ts`)
- **A header row or not:** a table whose first cell has `://` in it starts with its first sample. This is how pasted tables were already told apart.
- **Sheets for an existing collection** have no links and always need the header row. They get the same check.
- **Finding the separator:** the first line says what to try first. In a header row, it's the one that comes most often, leaving out those in quotes and those with a space after them, which belong to titles. In a line that starts with a link, it's the tab, because links can have many commas. If the rows have different lengths, the first line decides alone, and the file is refused if that isn't clear. (`workbook_util.py`)
- **API:** the parsed table has one new optional field, `missing_header_row`, with the columns as they were read and whether there were more cells.

</details>

## Merge Forward Advice

On `dev`, only imports conflict, in `SampleSheetWizard.vue` and `SampleSheetGrid.vue`. There are no design decisions.

<details><summary>Advice for the merge, and for other open branches</summary>

**`dev`:** in `SampleSheetWizard.vue`, keep only `import { BCardGroup } from "bootstrap-vue"`. `BLink` is gone on `dev`, and `useDebounceFn` moved to `useSampleSheetTable.ts`. In `SampleSheetGrid.vue`, keep all three imports.

Branches of mine that touch the same files and have no PR yet:

| Branch | What to do |
| --- | --- |
| [`workbook_header_words_26_2`](https://github.com/jmchilton/galaxy/tree/workbook_header_words_26_2) | In `SampleSheetGrid.vue`, keep both messages above the sheet and both imports |
| [`fetch_import_failures_26_2`](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2) | In `SampleSheetWizard.vue`, take its `submitted` and `wizardIsBusy`, with `parsingSheetTable` for `parsingPastedWorkbook`. It renames the selectors `grid_cell` and `grid_cell_input`, so `_assert_sheet_shows_samples` in `test_sample_sheet_tables.py` needs `cell` and `column_identifier`. Git doesn't report that one |
| [`sample_sheet_unique_identifiers_25_1`](https://github.com/jmchilton/galaxy/tree/sample_sheet_unique_identifiers_25_1) | In `SampleSheetWizard.vue`, pass its `linksPerRow` to `withAutoListIdentifiers(sheetTableRows.value, …)`, and drop its `pastedDataLooksPrePaired`. `isPairRow` in `sampleSheetTable.ts` does that now, also for `s3://` and `gs://` links. Its other conflicts are with `release_26.2` itself |
| [`import_checksum_columns_25_1`](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1) | Conflicts with `release_26.2` itself, in the same files as with this branch. In both parser files, keep this side where the separator is found and the rows are read |

</details>

## Risks

The one-way part is small: the API's answer for a parsed sample sheet gets one optional field. The stricter check is a two-way door, because it can be relaxed later without refusing anything that works.

<details><summary>Risk Details</summary>

- **Uploads that worked are refused,** as described above. Scripts that use the API get an error with status 400 and the same message.
- **The rule-based import shares the code that reads text files.** A mistake in finding the separator would reach it. Of 40,000 generated tables, all that the old code read correctly are still read correctly, except for files with commas or semicolons that have a tab in their first title. Those are refused.
- **A table without a header row and with its columns in another order** is still stored with swapped values if the user doesn't look at the sheet.
- **Nothing that is stored changes,** and existing sample sheets aren't touched.

</details>

<details><summary>Risk Review Advice</summary>

Please look at the two decisions: refusing a header row that doesn't match, where Galaxy could also put the columns in order by their names, and accepting a table without a header row, where Galaxy could also refuse it. Both are easy to change.

In the code, `_find_dialect` in `workbook_util.py` deserves the most attention, because both imports depend on it.

</details>

## Context

Builds on 🔀 #25257, which checks the header row of pasted tables, and on 🔀 #25538, which refuses incomplete rows in uploads. The bug is as old as sample sheets (25.1), but these two are only in 26.2. Alternative kept on 🌿[sample_sheet_table_headers_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/sample_sheet_table_headers_26_2_alt_original_scope) - without text files that have short rows, and without extra columns beside untitled identifiers in Excel files. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

***The rule that finds the separator of a text file was improved after the checks on scope, structure, tests and performance.*** It had [a review of its own](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/subagents/polish_review/), which compared it with the old code on generated tables. The speed was measured again and is about the same.

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one small expansion.</summary>

The expansion added text files with short rows, extra columns beside untitled identifiers in Excel files, and tests for the rule-based import. Left out, among others: a warning about commas without a header row, putting columns in order by their names, and accepting a header row that lacks the last columns. Each can be added later. The report also lists three ways to split the branch into smaller PRs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/scope_evaluation/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The function that finds the separator took its decisions in a hidden order, which is fixed.</summary>

It now counts the separators of the first line once, and every decision uses that count. The old and the new version gave the same result for 90,000 generated texts. Two functions for pasted tables became simpler too, with the same result for 600,000 texts.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/thermo_nuclear_review/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Three tests proved nothing and now do, and repeats are gone.</summary>

The code was broken on purpose in 36 places, and the tests caught 32. The other four are rare or harmless, such as blank cells to the right of a file with short rows.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/test_challenges_debrief/). Run via Claude Opus 5.6 at medium effort.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>Nothing needs a fix: finding the separator takes up to 3 ms for a usual sheet.</summary>

The slowest text of 10 MB that we tried, one line of commas, takes it 0.8 s. A pasted table that goes to the parser causes one request for each pause in typing. Lists of links cause none. The first round found that a large dataset, picked by mistake, was sent to the server as a whole. The limit of 10 MB comes from that.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/performance_challenges_debrief/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Eight findings, none of which led to a change.</summary>

Two describe what is meant to be so, such as refusing commas and short rows when the commas may belong to a link. Six are true but rare. An example is a tab inside the quoted first title of a file with commas. An earlier round led to one change: pasted tables with commas and a header row are read.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests come first. No refactoring was split off.</summary>

The tests in the first commit pass on `release_26.2` too. They protect lists of links, pairs and freely worded titles. The other commits are in the order in which the work was done.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/baseline_refactor/).

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass.</summary>

- [x] What does the user see when it fails? The form doesn't go on and says which column is wrong, for example 'Column 3 of the header row is "Batch", expected "Condition".', followed by the right order.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they give the parser and the form whole tables, and check the samples or messages that come out.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit has only tests of tables that already worked.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None: saved workflows and their runs are the same, and only reading a table for a sample sheet changes, in the form and in the API.
- [x] Who hits this in practice and what is the evidence? Anyone who moves a column in the spreadsheet or leaves out the header row; it was reproduced in a browser, but we know of no user report.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, four; each misses some sources of tables, refuses complete tables, or needs more rules.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_table_headers_26_2/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Unit tests of the parser:** header rows that don't match, tables without one, text and Excel files, sheets for an existing collection, and how text files are split, for both import forms.
- **Client tests:** which pasted tables and datasets go to the parser, and what the form shows.
- **Two browser tests:** a pasted table that is refused, then imported without its header row, and a dataset with a header row. Both check what Galaxy stored.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Import this workflow (**Workflows**, **Import**) and run it:

   ```yaml
   class: GalaxyWorkflow
   inputs:
     samples:
       type: collection
       collection_type: sample_sheet
       column_definitions:
       - {type: string, name: Condition, optional: false}
       - {type: string, name: Batch, optional: false}
   steps: {}
   ```

2. Click **Create**, then "Already have a completed workbook? Upload it here.", and choose this table as a `.tsv` file, with tabs between the columns:

   ```
   URI	Element identifier	Batch	Condition
   https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/1.bed	wt_1	monday	wt
   https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/2.bed	mut_1	friday	mut
   ```

   The form refuses it. Without the fix, the sheet shows the days under **Condition**.
3. Delete the first line and swap the last two cells in the others, so that the condition comes first. Upload the file again. The sheet has both samples, and a message that asks to check the columns. Without the fix, only `mut_1` is there.
4. Reopen the form, choose **Pasted Table** and paste the same table. The sheet is the same. Without the fix, **Condition** and **Batch** are empty.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
