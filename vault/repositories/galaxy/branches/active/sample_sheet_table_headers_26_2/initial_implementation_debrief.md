# Initial implementation debrief

All tables for a sample sheet now follow one rule, in the parser of uploaded sheets. A table with a header row must have the sheet's own columns, or it is refused. A table that starts with a link has no header row: every row is kept, and its columns are read in the sheet's order.

## What changed

| Where | Change |
| --- | --- |
| `sample_sheet_workbook.py` | Checks the header row, also for sheets of an existing collection. The message is the one that pasted tables had. Without a header row, the answer has `missing_header_row`: the order in which the columns were read, and whether cells next to them are unused |
| `workbook_util.py` | Tables with tabs are split at the tabs, even if every row has the same number of commas. A byte order mark isn't part of the first cell anymore |
| `useSampleSheetTable.ts` (new) | Sends a pasted table or a dataset to the parser if it has a header row, or values after the identifiers. Before, this code was in the wizard, for pasted tables with a header only |
| `sampleSheetTable.ts` | Was `pastedSampleSheet.ts`. Its comparison of the header moved to the server |
| `SampleSheetGrid.vue` | Says how a table without a header row was read |

## Choices

- **The fact is a field of the answer,** not an entry of `parse_log`. The form doesn't have to search for it, and `workbook_header_words_26_2`, which adds its own entry there, merges without a conflict in the parser.
- **Unused cells** are looked for only in the first column after the sheet's own. Galaxy's template has its instructions one column further, so these aren't taken for cells of the user.
- **Pasted pairs with names but no values** keep their names and the columns' defaults. They aren't sent to the parser. `sample_sheet_unique_identifiers_25_1` has the same lines, so they merge.
- **Short rows of pasted tables and datasets** are filled up before they are sent. The parser can't find the separator otherwise. Uploaded tables with rows of different lengths are still refused, as before.
- **The header check of pasted tables now needs a request,** so its message appears about half a second later than before.

## Checks

The new unit, component and browser tests pass, and so do the existing ones of these files and the browser test that pastes a plain list of links.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/sample_sheet_table_headers_26_2/differential-review/snapshots/20270102T093202Z-implementation-0dd0849b8169.json
  implementation @ 0dd0849b8169 vs origin/release_26.2 (merge-base 6452a70cad88)
  first snapshot: 5 commits, 18 files, 53 hunks
```
