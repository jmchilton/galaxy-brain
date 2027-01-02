# Debrief: sample sheet tables with a missing or different header

## Result

The finding is right, and part of it is worse than described. Checked on 2027-01-02 in a browser, with `release_26.2` at `6452a70cad8` and `dev` at `f7bed96c7b2`:

| What | How | Result |
| --- | --- | --- |
| Tables in the form of a workflow with a sample sheet input | [reproduce_browser.py](reproduce_browser.py), on both versions | As in the proposal's table |
| The parser of uploaded tables | [reproduce_parser.py](reproduce_parser.py), on 25.1, 26.0, 26.1, 26.2 and `dev`, text and Excel | The same on all five |

New compared with the finding:

- **Columns in another order are swapped and stored.** The finding only saw that `Group` is accepted in place of `Condition`, which does no harm by itself. With two text columns the other way round, each sample gets the wrong condition, and Galaxy says that the import worked. This is the main reason to file.
- **Dataset As Table** loses the values too, and takes a header for a sample.
- **Required whole numbers become 0** when they are lost.
- **Pairs** pasted without a header lose their names as well, unless the file names give the same ones.

The table in the proposal's "To reproduce" was run through the parser, but not in a browser. The browser runs used generated links.

## Grouping

The finding has seven observations. Two belong together and make this issue: the uploaded table and the pasted table. They have one cause, as each source of a table has its own rule for the header.

| Left out | Verdict | Why |
| --- | --- | --- |
| **Tab** goes from the last column to the next sample's identifier, and typing replaces it | Too small for an issue, worth a fix | Reproduced on 26.2 and `dev`, in 25.1 too (read). The text shows in the sheet, and Galaxy's own browser test presses Tab twice to avoid it. See below for what `fetch_import_failures_26_2` changes |
| **Back** discards what was typed in the sheet | Too small for an issue, worth a fix | Reproduced on 26.2 and `dev`. The box for the pasted table is empty after **Back** as well, but its old text still counts, and **Next** makes the sheet again |
| A required text column can stay empty | Belongs with finding 18 | The sheet doesn't check its values before the import. The server accepts an empty text, unless the column has a validator. A required number starts as 0, which looks like a real value |
| Long links are cut off where they differ | Too small | The column can be made wider. `issue_25617_sample_sheet_narrow_26_0` gives columns a smallest width of 125 pixels, which doesn't show the end of a link either. Showing the whole link on hover would do |
| An uploaded text file without tabs gives an empty sheet | Fixed | #25538, in 26.2 after rc1 and in `dev`. The form stays on its page and shows the reason. Checked in the browser on 26.2. 25.1 to 26.1 still open an empty sheet (read) |

## Found on the way

- **Tab and `fetch_import_failures_26_2`.** That branch makes the links in the sheet editable, and accepts any text that isn't empty. Tab should then lead from the last column to the next sample's *link*, so the same typing would replace it (read, not run). A fix for Tab should come with that branch or right after it. It can't just skip these columns without leaving another way to edit them with the keyboard.
- **A sheet stays after choosing another source** in this form too, not only in the rule-based import. After an upload, **Back**, and a pasted table without a header, `initialElements` in `SampleSheetWizard.vue` still returns the uploaded sheet (read, not run). It fits a fix for **Back**, as both are about what the form keeps between its steps.

## Duplicates and overlap

Nothing covers it. Searched issues and PRs, open and closed, for sample sheets with headers, pasted tables, column order, AG Grid and Tab, and the galaxy-brain records.

- **#25257** (26.2) added the check of a pasted header. It says that tables without a header are unchanged, and that "the header is the way to bring metadata in". So leaving the values out was a known limit. Doing it without a message wasn't discussed.
- **`workbook_header_words_26_2`** reads only the headers to the right of the sheet's own columns. It doesn't compare the sheet's own headers, so `Group` is still accepted there. Its message about unused columns is useful for cells without a header.
- **`sample_sheet_unique_identifiers_25_1`** recognizes pasted pairs with a name in the third column, and keeps the name. It still leaves the values after it out.
- **`fetch_import_failures_26_2`** and **`issue_25617_sample_sheet_narrow_26_0`** don't touch this.
- **#20831**, the tracking issue for sample sheets, has an item about the keyboard in AG Grid, "postpone until a Grid replacement is ready?". It concerns Tab, not this issue.

## Oldest release

25.1, where sample sheets are new. A fix fits 26.2 best: the check of a pasted header, its message and the error for a refused upload are only there. A fix for 25.1 would need these first.

## Choices for the implementer

1. **Header with other columns:** refuse with the message of pasted tables (proposed), or put the columns in order by their names?
2. **No header:** read the columns in the sheet's order and show them (proposed), or refuse? The first is easier for users, the second can't miss a swapped order.
3. **Tables that work today** with another title, such as `Group`, would be refused. #25538 made the same choice for incomplete rows.
4. **Order of the branches:** `workbook_header_words_26_2` changes `parse_workbook` and `_read_extra_column_headers`, and `sample_sheet_unique_identifiers_25_1` changes how pasted rows are named. Build on the first, or wait for it.

## Review

A fresh subagent checked the proposal against the code, the cited PRs and the logs. It found no duplicate and no wrong premise. It corrected the part about pairs: the pairing step does list the names and conditions, as unmatched files. It closed a gap in the approach, where rows of four links would have gone to the parser. It ran the table of "To reproduce" through the parser of 26.2, with and without its header, and a sheet for an existing collection. It applied the proposed check to the parser's unit tests on 26.2, and none would be refused.

Left over: the code of 25.1 to 26.1 for pasted tables was read, not run.
