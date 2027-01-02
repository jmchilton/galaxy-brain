# Implementation debrief

All tables for a sample sheet follow one rule now, whether they are uploaded, pasted or a dataset. A header row must have the sheet's own columns in their order, or the table is refused with a message that names the wrong column. A table that starts with a link has no header row: every sample is kept, its columns are read in the sheet's order, and the form says so.

Head `ccf2c4adcc1`, 26 commits on `release_26.2`, about 490 lines of code added and 230 removed without tests and generated code. The last four commits are from the [polish](polish_debrief.md).

## Questions for John

The coordinator decided these, not John:

1. **Is it right to refuse a header that doesn't match?** This also refuses tables that import correctly today: one with `Group` for `Condition`, and one that only lacks the last columns, even optional ones. If a column is added at the end of a workflow's sheet, templates downloaded before are refused. Pasted tables already had this rule.
2. **Is it right to accept a table without a header row?** Galaxy can't check its order then. It tells the user to look.
3. **Is `release_26.2` the right base?** The bug is in 25.1 too. The checks that this builds on are only in 26.2.
4. **Should Galaxy import the cells beyond the sheet's columns?** Without a header row, they aren't used, and the form warns about them.

New from this branch:

5. **Should the form warn about a pasted table or dataset with commas and no header row?** The commas stay part of the link, as before, because links can have commas. The help says to use tabs. A warning would also appear for valid links, such as UniProt's.

## What changed

| Where | Change |
| --- | --- |
| `sample_sheet_workbook.py` | Checks the first row, also for sheets of an existing collection. Without a header row, the answer has `missing_header_row` |
| `workbook_util.py` | Finds the separator of a text file more reliably, skips blank rows at the top, and ignores a byte order mark. Uploads with short rows are read, and so is Galaxy's template saved with commas. **The rule-based import uses this too** |
| `sampleSheetTable.ts`, `useSampleSheetTable.ts` | Send pasted tables and datasets to the same parser as uploads, up to the 10 MB that uploads can have |
| `SampleSheetGrid.vue` | Says how a table without a header row was read |

The API schema has one new optional field, and the client schema is regenerated.

## Process

- **One scope expansion** of two, with three small additions, see the [rescope debrief](implementation_rescope_debrief.md). The [second evaluation](scope_evaluation.md) keeps the scope.
- **Hardening ran in full twice,** once before and once after the expansion: tests, browser tests, performance, Codex, code quality and scope. The first round is in `earlier_drafts/1/`.
- **The history isn't restructured,** because the branch was already pushed, see [baseline_refactor.md](baseline_refactor.md).
- **Reviewed during the polish:** the commits after the second round of hardening, see [polish_review.md](subagents/polish_review.md) and the [polish debrief](polish_debrief.md).

## Checks

The checks of the final head are in the [polish debrief](polish_debrief.md#checks).

## Merging with other branches

| Branch | Conflicts |
| --- | --- |
| `release_26.2` | None |
| `workbook_header_words_26_2` | `SampleSheetGrid.vue`: both add a message above the sheet. Keep both. The parser merges, and its tests pass on the merged code |
| `fetch_import_failures_26_2` | One place in `SampleSheetWizard.vue`, where the form counts as busy. It also renames two selectors, so one line in `_assert_sheet_shows_samples` needs `cell` and `column_identifier` |
| `sample_sheet_unique_identifiers_25_1` and `issue_25617_sample_sheet_narrow_26_0` | Both conflict with `release_26.2` by themselves. This branch adds small ones in `SampleSheetWizard.vue` |
| `import_checksum_columns_25_1` | Conflicts with `release_26.2` by itself, in the same files. In both parser files, keep this branch's side where the separator is found and the rows are read |
| `dev` | Imports in `SampleSheetWizard.vue` and `SampleSheetGrid.vue`. In the first, keep only `BCardGroup` |

## Known limits

- **Pasted links with commas and spaces** are cut at the spaces, as before. With enough cells, such a table now goes to the parser and gives wrong values, which show in the sheet.
- **An empty title for the identifiers** is refused if the sheet has no own columns.
- **A header separated by spaces,** with a comma in a freely worded title, is refused now.
- **A file with commas or semicolons** is refused if its first title has a tab that isn't in quotes. Without a header row, such a tab in the first row splits the table at the tabs, and the sheet shows wrong values.
- **Rows that are longer than the header row** are read in files with tabs. The cells without a title are left out without a message.
- **`sample_sheet_unique_identifiers_25_1` has a flaw that this branch fixed in the same lines:** its `isUrl` doesn't know `s3://` and `gs://`, so a row with four such links would not be paired anymore.
