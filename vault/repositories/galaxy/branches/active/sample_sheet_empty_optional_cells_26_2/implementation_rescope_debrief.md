# Rescope debrief

**The expansion:** if a row of a text table ends before its last columns, the optional cells it lacks are now read as empty cells. The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended it.

| Last row, in an optional column for any text | Before | Now |
| --- | --- | --- |
| `link ⇥ name ⇥` | `""` | `""` |
| `link ⇥ name` | `null` | `""` |

- **Why:** the two rows look the same to a user. `null` in a column for text stops some steps of **Apply rules**. `sample_sheet_table_headers_26_2` reads many more short rows, so they will become common.
- **How:** three lines in `_match_rows_to_column_types`, and one test that fails without them.
- **Files without the optional columns:** a file whose header and rows all stop before an optional column is read the same way, in a table of any size. An optional column for any text is then `""` for every sample, where it was `null`.
- **Required columns:** a missing cell stays missing, as before. In a new sheet it is refused. In a sheet for an existing collection it takes the default of its column.
- **Optional columns in a sheet for an existing collection:** a missing cell used to take the default of its column too, or false for yes or no. Now it is empty, like a cell that is written but empty. Users can reach this by picking a text file there.
- **The version before** is kept as [an alternative](alts/original_scope.md).
