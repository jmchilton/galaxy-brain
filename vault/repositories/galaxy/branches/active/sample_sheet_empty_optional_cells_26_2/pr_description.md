Fix sample sheets that can't be imported from a pasted table or a text file - one empty cell in an optional column was enough to stop the whole import.

A sample sheet is a collection with a table: each sample has a file and values such as its condition. This one is for a ChIP-seq workflow. The column `Control` is optional, and names the sample that another one is compared with. The control itself has none:

| URI | Element identifier | Condition | Replicate | Control |
| --- | --- | --- | --- | --- |
| `https://example.org/SRR5680995.txt` | SRR5680995 | input | 1 | |
| `https://example.org/SRR5680996.txt` | SRR5680996 | H3K4me3 | 1 | SRR5680995 |
| `https://example.org/SRR5680997.txt` | SRR5680997 | H3K27me3 | 1 | SRR5680995 |

As an Excel file, this table is imported. As text, nothing was, and the message didn't help:

> Failed to create sample sheet collection for supplied input. Unknown error encountered while running your data import job, this could be a server issue or a problem with the upload definition..

Most kinds of optional columns had this problem. Now an empty cell has no value, `null`, as from an Excel file. Only where empty text was accepted, it stays empty text:

| Empty cell in an optional column | Pasted table or text file, before | Now |
| --- | --- | --- |
| Number, yes or no | ❌ import fails | ✅ no value |
| Identifier of another sample | ❌ import fails | ✅ no value |
| Text with a list of allowed values | ❌ import fails | ✅ no value |
| Text with a validator that refuses empty text | ❌ import fails | ✅ no value |
| Other text | ✅ empty text, `""` | ✅ the same |

**Sheets made from links only** are fixed too. There, the import could fail if a cell was left alone, in a column for allowed values, for another sample or for text that can't be empty.

***Required columns are read as before,*** and the server's check is as strict as before. A script that sends `""` for a number still gets an error, and can send `null`.

***Blank Excel cells and sample sheets that are already stored stay as they are. The error message isn't changed here,*** so an empty cell in a required column can still lead to it.

## What changes for sheets that work today

***Some optional cells of sheets that can be imported today are stored differently:***

| Optional cell | Before | Now |
| --- | --- | --- |
| Only spaces, in a column that accepts empty text | the spaces | `""` |
| Only spaces, in a yes or no column of a text file | `false`, which means "no" | `null` |
| Missing from a text file, in a column that accepts empty text | `null` | `""` |
| Missing from a text file, in a sheet for an existing collection | the default of its column, or `false` for yes or no without one | empty: `""` in a column that accepts empty text, otherwise `null` |

Most columns for text accept empty text. A cell is missing if its row ends early, or if the file doesn't have the column at all. In the last row of this table, a default is lost without a message. ***A default was never used for a cell that is there but empty.*** So until now, a tab at the end of a line, which nobody sees, decided about it. Few people should meet this, as Galaxy's own template for an existing collection is an Excel file with all columns.

***Small text tables with a short row are still refused,*** with "Could not determine delimiter". That takes [`sample_sheet_table_headers_26_2`](https://github.com/jmchilton/galaxy/tree/sample_sheet_table_headers_26_2), see [below](#merge-forward-advice). Until it is merged, short rows are mostly read in longer tables only.

<details><summary>Rare changes and limits</summary>

- **Only spaces, where a validator accepts spaces but not empty text:** the spaces were stored, and now the cell is `null`.
- **Allowed values with `""` among them:** a cell that is emptied in the sheet is now `""`, and was `null`.
- **Expressions that only Python can read,** such as `(?i)^[a-z]*$`: the browser can't tell if they accept empty text. A cell that is left alone or emptied in the sheet is then `null`, and was `""`. Both are valid.
- **An allowed value that is only a space** can't be chosen from a table in an optional column anymore.
- **Any text from Excel:** a blank cell is still `null`, and `""` from a text table. The branch doesn't change this difference.
- **Yes or no, left alone in a sheet of links:** still `false`.

</details>

<details><summary>How it works</summary>

- **One rule:** an empty cell of an optional column is `""` if the column accepts that as a value, otherwise `null`. Blank Excel cells were `null` already and stay so.
- **Server:** `accepts_empty_text` in `sample_sheet_util.py` gives `""` to the check that every value has to pass anyway. `_column_value` in `sample_sheet_workbook.py` uses it for each empty cell.
- **Browser:** `emptyCells.ts` has the same rule, for cells that are left alone or emptied in the sheet.
- **Both are tested with one list of columns,** `sample_sheet_empty_cells_spec.yml`, so that a change on one side only makes a test fail.

</details>

## Merge Forward Advice

We don't predict any conflicts with `dev`. A trial merge had none, and the tests of the parser passed on it.

***Two other branches should be in the same release as this one.*** They are mine and have no PR yet. Each can be merged before or after this one:

| Branch | Why it matters here | What to do |
| --- | --- | --- |
| [`sample_sheet_table_headers_26_2`](https://github.com/jmchilton/galaxy/tree/sample_sheet_table_headers_26_2) | It reads small tables with a short row, and sends more tables to this parser. With an empty cell, those need this fix | Simple conflicts in three files, see below |
| [`fetch_import_failures_26_2`](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2) | It renames selectors that the browser test of this branch uses. In different releases, the test would break when one is merged into the next | ***Git reports no conflict, but the browser test fails*** until it is changed, see below |

<details><summary>Advice for these merges</summary>

**`sample_sheet_table_headers_26_2`**

- `sample_sheet_workbook.py` and `test_sample_sheet_workbook.py`: keep the imports of both sides.
- `workbook_util.py`: both branches add the same small function. Keep `is_empty_cell_value`, and use it where the other branch calls `_is_empty_value`.

A trial merge done this way passed the tests of the parser, and read a table of two samples with a short row. The browser tests weren't run on it. After both are merged, files that lack an optional column are refused if they have a header row, because that branch wants all columns in it.

**`fetch_import_failures_26_2`**

In `test_sample_sheet_empty_cells.py`, change `grid_cell` to `cell`, `grid_cell_input` to `cell_input`, and `column_name=` to `column_identifier=` in the calls of these two.

</details>

## Risks

Risks are small. No API changes its form, and the rule can be changed later (a two-way door). Sheets that are imported in the meantime keep their values.

<details><summary>Risk Details</summary>

- **Values that are stored differently,** as listed above. Existing sample sheets aren't touched.
- **More sheets with `null`:** a text table can now give `null`, as an Excel file already does. Tools and rules that can't handle it will meet it more often. Some steps of **Apply rules** stop on it, which is an older bug.
- **The rule is written twice,** in Python and in TypeScript. The shared list of columns is there to catch a change to only one of them.

</details>

<details><summary>Risk Review Advice</summary>

Please look at two decisions. The first is that plain text stays `""` and doesn't become `null`. The second is that a cell missing from a text file no longer takes a default, in a sheet for an existing collection. Keeping the default there would need a special case in the parser, and a tab at the end of a line would decide again.

In the code, `matchesEmptyText` in `emptyCells.ts` is the least obvious part. It tells if an expression written for Python accepts empty text. If it isn't sure, the cell is `null`, which the server takes in every optional column.

</details>

## Context

Follow-up to 🔀 #25540, which made Excel and text files give the same values, but left out empty cells. Pasted tables have the problem since 🔀 #25257, as their values weren't read before. Text files have it since sample sheets exist (25.1), but the parser was rewritten for 26.2. Alternative kept on 🌿[sample_sheet_empty_optional_cells_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/sample_sheet_empty_optional_cells_26_2_alt_original_scope) - without cells that are missing from a text file, which stay as they are today. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one small expansion.</summary>

The expansion added cells that are missing because a row ends early. Left out, among others: defaults for empty cells of a table, missing cells of required columns, and `""` for blank Excel cells in text columns. The report also lists three ways to split the branch into smaller PRs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/scope_evaluation/). Run via Claude Opus 5.6 at the session's default effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No structural problems. A wrong docstring was corrected, and two equal branches of a function are one.</summary>

The rule has one place on the server and one in the browser. The review also compared both for 48 expressions, each also negated. The browser never took `""` where the server refuses it. The commit that came out of this review was checked while polishing: the function gives the same result as before for all 798 combinations of column and value that were tried.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/thermo_nuclear_review/). Run via Claude Opus 5.6 at the session's default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Without the fix, 59 of the 162 tests in the parser's file fail, each at its own check.</summary>

The test of a row that ends early became a table of two lines, and compares the whole row. The baseline tests pass with and without the fix.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/test_challenges_debrief/). Run via Claude Opus 5.6 at the session's default effort.

</details>

### ➖ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>Not run, as no request, query or polling changes. Only the parser was measured.</summary>

A text table of 20,000 samples with six empty columns takes up to 0.25 s, and 0.1 to 0.14 s without the branch.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/performance_challenges_debrief/).

</details>

### ✅ Second Frontier Model Review

<details><summary>Two findings, both true and described above as limits.</summary>

They are small tables with a short row, and expressions that only Python can read.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ➖ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests come first. No refactoring was split off.</summary>

Two small parts could go first as refactorings. The branch was already pushed, so its history stayed as it is.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/baseline_refactor/). Run via Claude Opus 5.6 at the session's default effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? The same as before: an empty required cell usually stops the import with a message that doesn't name the cell.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they parse whole sheets and clear cells without mocks, and one list of columns checks both the server and the client.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, in the first commit. A later commit merges some of them into the shared list.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/sample_sheet_empty_optional_cells_26_2/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Unit tests of the parser:** each column of the shared list with an empty cell and with a cell of spaces, from text and from Excel. Also required columns, and a row that ends early.
- **Client tests:** the same list, for cells that are emptied in the sheet, and the values that cells start with.
- **Two browser tests:** a pasted table with empty cells in six kinds of optional columns, and a sheet of links whose cells are left alone. Both check what Galaxy stored.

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
       - {type: int, name: Replicate, optional: true}
       - {type: string, name: Condition, optional: false}
   steps: {}
   ```

2. Click **Create**, choose **Pasted Table** and click **Next**.
3. Paste this table, with tabs between the columns. There are two tabs after `mut_1`:

   ```
   URI	Element identifier	Replicate	Condition
   https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/1.bed	wt_1	1	wt
   https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/2.bed	mut_1		mut
   ```

4. Click **Next** and **Import**. The sheet is imported. Without the fix, it fails with the error at the top.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
