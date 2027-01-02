# Screenshots

Screenshots successfully obtained, with Playwright on `c8619833c60`. All three show what they should.

| Screenshot | Shows |
| --- | --- |
| `sample_sheet_table_other_columns.png` | A pasted table with `Replicate` before `Condition` is refused. The message names the column and the right order |
| `sample_sheet_table_without_header_row.png` | The same samples without a header row. All three are in the sheet, and the form says how it read the columns and that the cells after them aren't used |
| `sample_sheet_table_dataset_with_header_row.png` | The samples of a dataset with a header row, without a note |

The help above the text box was reworded after this, in `44d7245e3e3`, because its last sentence ran on from the column names. The first screenshot has the old text.

The samples' links start with `base64://`, because the test brings its own files.
