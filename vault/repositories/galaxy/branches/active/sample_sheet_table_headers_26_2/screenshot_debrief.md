# Screenshots

Screenshots successfully obtained, with Playwright on `ccf2c4adcc1`. All four show what they should.

| Screenshot | Shows | In the PR description |
| --- | --- | --- |
| `sample_sheet_upload_other_columns.png` | An uploaded table with `Batch` before `Condition` is refused. The message names the column and the right order | Yes |
| `sample_sheet_table_without_header_row.png` | A pasted table without a header row. All three samples are in the sheet, and the form says how it read the columns and that the cells after them aren't used | Yes |
| `sample_sheet_table_other_columns.png` | A pasted table with `Replicate` before `Condition` is refused, below the new help text | No |
| `sample_sheet_table_dataset_with_header_row.png` | The samples of a dataset with a header row, without a note | No |

The first one comes from a small script, as no browser test of the branch uploads a file. The others come from `test_sample_sheet_tables.py`. Their links start with `base64://`, because the test brings its own files.
