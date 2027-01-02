# Review of the first implementation

No blocking bugs. Two findings were fixed, one was avoided by taking a change back, and one was left.

- **Fixed: common escapes in expressions.** `\-` or `\_` outside a class is an error in JavaScript with the flag `u`. So a cell with such a validator would have been stored as `null` instead of `""`. They are now rewritten first.
- **Fixed: references to groups.** `^(["'])?\w*\1$` matches empty text in JavaScript but not in Python. The client now uses `null` for these.
- **Taken back: typed spaces as an empty cell.** They let a sample be renamed to a space that other cells then refer to.

Not acted on:

- **Rows that are too short:** the missing cells are sent as `null`, also in a column for any text, where a written empty cell is `""`. Every optional column accepts that, and it was so before.

<details><summary>What the reviewer checked</summary>

- **Base and branch side by side:** 19 kinds of columns, optional or required, as TSV, CSV and Excel, with the column last or not, and 18 cell values, 4,104 combinations. The only accepted values that are now stored differently are cells of whitespace in optional columns. Nothing changed for required columns. No-break and ideographic spaces count as whitespace.
- **Every blank cell of an optional column** passes the server's check, for all 19 kinds and the three formats.
- **Expressions:** about 84,000 generated cases, each also negated. The client accepted what the server refuses in 7, all with references to groups, which is fixed now.
- **By reading:** existing collections, remote files, paired links and a dataset as table all start their cells through `initialColumnValues`, so they get the fix. ag-grid hands over `null` or `""` for emptied cells, and both work. **Sample sheet to tabular** handles `null`.
- An allowed value that is only a space can't be used in an optional column of a text or Excel table anymore.

</details>
