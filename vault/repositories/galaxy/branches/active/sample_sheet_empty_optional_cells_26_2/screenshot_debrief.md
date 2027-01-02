# Screenshot debrief

**Screenshots successfully obtained.** Both are from `test_sample_sheet_empty_cells.py`, run with Playwright at `923b9c7cd6e`. The branch changes values, not how the sheet looks.

| File | Shows |
| --- | --- |
| `screenshots/sample_sheet_empty_cells_pasted_table.png` | A pasted table. Every optional cell of the second sample is empty, and the batch of the first was emptied in the sheet. Before this branch, the import stopped here. |
| `screenshots/sample_sheet_empty_cells_left_alone.png` | A sheet of links, with the optional cells left alone. |

- **Yes or no:** an empty cell of a table is a box with a dash. A cell left alone in a sheet of links is an empty box, which is saved as `false`.
- **Column titles are cut off.** `issue_25617_sample_sheet_narrow_26_0` is about that.
