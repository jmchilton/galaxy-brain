# Debrief: empty cells in optional columns of a sample sheet

## Result

The finding is right, and covers more than whole numbers. Checked on 2027-01-02 on `release_26.2` at `11dcd0b704f`:

| What | How |
| --- | --- |
| The form of a workflow, in a browser | [reproduce_browser.py](reproduce_browser.py), its `test_form` |
| The API, for eight kinds of columns | The same file, its `test_api` |
| The parser of text and Excel tables with the server's check of its values | [reproduce_parser.py](reproduce_parser.py), on 25.1, 26.0, 26.1, 26.2 and `dev` (`a6a05e651e6`): the same result on all five |

New compared with the finding:

- **Numbers, yes or no, allowed values, identifiers of other samples, and validators that refuse empty text** all stop the import. Only plain text, with or without suggestions, can be empty.
- **Galaxy's own example is hit.** The ChIP-seq sheet of its browser tests has an optional column for the control sample, which the controls leave empty. As a pasted table it can't be imported.
- **Pasted links without a table fail too,** if such a column has allowed values or names another sample, and nobody types in it. The finding says that empty cells work there, which is only true for numbers.
- **A cell with only a space** is refused as well, and becomes "no" in an optional yes or no column.

## What an empty cell does

Optional columns. `null` is accepted, `""` is refused unless the table says otherwise.

| Column | Text file, pasted table | Excel | Links only | Emptied in the sheet | API, `""` / `null` |
| --- | --- | --- | --- | --- | --- |
| Whole number, number | `""` | `null` | `null` | `null` | refused / accepted |
| Yes or no | `""` | `null` | `false` | `null` | refused / accepted |
| Text, also with suggestions | `""`, accepted | `null` | `""`, accepted | `""`, accepted | accepted / accepted |
| Text with allowed values | `""` | `null` | `""` | `null` | refused / accepted |
| Text with a validator that refuses empty text | `""` | `null` | `""` | `""` | refused / accepted |
| Identifier of another sample | `""` | `null` | `""`, or `null` if the workflow editor made the column | `null` | refused / accepted |

- **Dataset As Table** doesn't read these columns on 26.2, so it behaves like links only, and the values are lost (row I). A dataset with the numbers 1 and nothing was imported with `null` for both samples.
- **A sheet for an existing collection** starts like links only. Only Excel files can be dropped on it, so text files hardly matter there. With a column of allowed values left alone, the import is refused at once, and the form shows the reason, "was not in specified list of valid values as expected", without the row or column.
- **Required columns:** an empty cell is refused from text and from Excel, except that text accepts an empty text, and takes an empty yes or no for "no". That is finding 18.
- "Links only" and "Emptied in the sheet" are for columns without a default. The second is read, not run. In 25.1 to 26.1 an emptied number with decimals is refused in the sheet (read).
- The workflow editor stores `null` as the default of an identifier column. gxformat2 drops a default of `null`, so the same workflow as a `.gxwf.yml` file gets `""`.

## A trial of the proposed fix

The proposed rule was tried as a change of about 25 lines in `sample_sheet_workbook.py`, `workbooks.ts` and `useSampleSheetGrid.ts`. In the browser, these were then imported with `null` in the empty cells: the `.tsv` file with a whole number, the ChIP-seq table, allowed values pasted and left alone (also with the editor's default), and an identifier left alone. The sheet no longer showed "Invalid Number". All 96 tests of the parser and the server's check pass with it. The client's unit tests weren't run, and it was not kept as a branch. The trial used `null` for every column with a validator. The review then found that some validators accept `""`, so the proposal now asks whether `""` is valid first. That part wasn't tried.

## The message and the sheet with 0 datasets

Neither is part of this problem, and `fetch_import_failures_26_2` (row C) covers neither. Both happen whenever the server refuses a value at the end of an import, and go away here only because the values become valid.

- **"Unknown error encountered while running your data import job":** C reads the reasons of failed downloads, where the job ends `ok`. Here the job ends in an error, and C keeps this text for it (`fetchJobErrorMessage`). The reason is in the job's `job_messages`, which the form doesn't read.
- **The sheet in the history:** it isn't marked as failed. It stays in the state `new` with a clock, as if it were still being filled. The history says 0 datasets, though the API shows the samples before the refused one. The form does take it out of the workflow input.

Both fit row K, which is about values that the server refuses after the sheet didn't.

## Duplicates and overlap

Nothing covers it. Searched issues and PRs, open and closed, in `galaxyproject/galaxy` and John's fork, and the galaxy-brain records.

- **#25540** (merged, 26.2 after rc1) describes the difference between text and Excel in its PR text and leaves it. Its [scope evaluation](../../../branches/merged/workbook_numeric_cells_26_2/scope_evaluation.md) recommended the fix for numbers and yes or no, as one line, and its record still lists that as open for John.
- **#25538** (merged, 26.2 after rc1) is about blank rows. It defines an empty cell as nothing or only spaces.
- **#20830** (merged, 25.1) is about the default of optional numbers in the workflow editor.
- **#20831**, the tracking issue, has an open item about showing that a column is optional. It doesn't cover this.
- **`sample_sheet_table_headers_26_2`** (row I) changes how a table is found and split, not the values. Its parser gives the same result for every kind of column. It sends datasets and tables without a header to this parser, where 26.2 loses their values. So empty cells will stop those imports too, and this fix should be in the same release.
- **`workbook_header_words_26_2`** (F), **`sample_sheet_unique_identifiers_25_1`** (D2), **`fetch_import_failures_26_2`** (C) and **`issue_25617_sample_sheet_narrow_26_0`** change neither the functions of the fix nor this behavior.

## One branch with row K?

No. I recommend two branches, this one first, and K on top of it.

- This one only lets valid tables in, is small, and has no question that has to be answered first.
- K makes the sheet refuse more: validators, empty required text, required numbers that start as 0. Each of these needs a decision.
- They meet in two functions, `initialValue` and `parseSampleSheetValue`. The rule "may this cell be empty?" from here is what K needs to mark the cells that may not.

If they are joined anyway, the proposal would be: *the sheet knows for each cell whether its value will be accepted. Empty optional cells are fine and have no value. Empty required cells and values that a validator refuses are marked, and **Import** names them instead of starting. If the server still refuses a value, the form shows its reason.* This proposal would be the first part of it.

## Oldest release

25.1, where sample sheets are new, for uploaded text files and for cells left alone. Pasted tables have it since 26.2, as their values weren't read before #25257. A fix fits 26.2 best, as #25540 rewrote that part of the parser there. For 25.1 it would have to be written differently, and the merge forward would conflict.

## Choices for the implementer

1. **Plain text columns:** keep `""` for text files and `null` for Excel (proposed), or make them agree? `null` for text would break rules of **Apply rules** that join or match that column. `""` for Excel would be the safer way to agree.
2. **Yes or no, left alone in a sheet of links:** keep "no" (proposed), or leave it empty? Empty is more honest, but it changes what is stored, and the cell may lose its checkbox.
3. **Validators:** may an optional cell be empty although a validator refuses empty text? Proposed: yes, as from Excel and as the server does for `null`. Where the validator accepts `""`, it stays `""`, so nothing that works today is stored differently. The sheet doesn't look at validators, so it needs a small check, or leaves these to row K.
4. **Base:** `release_26.2`. It doesn't need row I's branch.

## Review

A fresh subagent checked the proposal against the code, the PRs and the logs, and ran each kind of column through the parser itself. It found no duplicate and no wrong premise. It closed the gap about validators that accept empty text, and corrected when "Invalid Number" shows, since when pasted tables are affected, and the steps to reproduce.

Left over: a text table whose rows lack the last, empty cell is refused on 26.2 with "Could not determine delimiter". The form shows that message. Row I's branch reads such tables, and then the cell counts as empty (parser run).
