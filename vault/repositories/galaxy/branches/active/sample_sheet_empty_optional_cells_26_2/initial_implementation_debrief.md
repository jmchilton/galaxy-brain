# Initial implementation debrief

An empty cell in an optional column of a sample sheet no longer stops the import. It has no value, `null`, as from an Excel file, unless the column accepts empty text. Then it stays `""`.

## The rule

Empty text is accepted if the server's own check accepts `""` for the column. That is the case for plain text, for a validator such as "at most 10 characters", and for allowed values that contain `""`.

| Optional column | Before, from text | Now, from text | Excel, unchanged |
| --- | --- | --- | --- |
| Number, yes or no, identifier of another sample | `""`, refused | `null` | `null` |
| Allowed values, or a validator, that refuse `""` | `""`, refused | `null` | `null` |
| Allowed values, or a validator, that accept `""` | `""` | `""` | `null` |
| Any text | `""` | `""` | `null` |

- **Only spaces:** an empty cell in optional columns, from text and from Excel.
- **Required columns:** unchanged.
- **Cells left alone in a sheet of links,** and cells that are emptied, follow the same rule. An untouched yes or no cell stays `false`.

## Where it is

- **Server:** `accepts_empty_text` in `sample_sheet_util.py` asks `validate_column_value`. `_match_rows_to_column_types` in `sample_sheet_workbook.py` uses it.
- **Client:** `acceptsEmptyText` in the new `emptyCells.ts`, used by `initialValue` and `parseSampleSheetValue`. The client has no copy of the server's validators, so it has a small one for empty text only.
- **Both** are tested with one list of columns, `sample_sheet_empty_cells_spec.yml`, as is done for the column titles of import sheets.

For row K: a cell may be empty if its column is optional or accepts empty text. `acceptsEmptyText` is also false when the client can't tell, for an expression that only Python can read. A required cell must not be refused because of that.

## Choices

- **Expressions in validators:** the server uses Python's, the client JavaScript's. Where the client can't be sure what one means for empty text, the cell is `null`, which the server takes in every optional column.
- **Spaces typed into the sheet** are handled as before: refused, or kept in a text column. Reading them as empty let a sample be renamed to a space.

## Tests

The parser and the server's check passed. Client, `Collections/sheet`: 83 passed. Two new browser tests passed with Playwright: a pasted table with an empty cell in six kinds of columns, and a sheet of links whose cells are left alone. mypy and `vue-tsc` have nothing new.

## Snapshot

```
created .../differential-review/snapshots/20270102T130855Z-implementation-a6b1b4869ce6.json
  implementation @ a6b1b4869ce6 vs origin/release_26.2 (merge-base 11dcd0b704f7)
  first snapshot: 4 commits, 16 files, 25 hunks
```
