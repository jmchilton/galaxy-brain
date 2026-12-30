Screenshots successfully obtained.

Retaken on Playwright with the code in `29241de4bf3`. The `narrow` ones are from `test_pasted_sheet_layout_narrow_window`, in an 800 x 900 window with the history panel open. The last is from `test_steps_fit_between_side_panels`, at 1010 x 900 with the tool panel open too. The files are in `screenshots/`, which isn't committed.

| File | Shows |
| --- | --- |
| `sample_sheet_wizard_narrow_source.png` | Numbered steps on three rows, source cards in one column |
| `sample_sheet_wizard_narrow_workbook.png` | The three workbook cards stacked |
| `sample_sheet_wizard_narrow_paste_box.png` | The paste box inside its step |
| `sample_sheet_wizard_narrow_table.png` | The table with full sample names |
| `sample_sheet_wizard_narrow_options.png` | Type, reference and collection name on their own rows |
| `sample_sheet_wizard_between_side_panels.png` | Step labels on two lines inside the wizard. Wrapped labels are centered, so they don't line up with "Fill sheet", which fits on one line |

On Selenium, scrollbars take up some of the width, so the search icon beside Type and the Reference menu move to a second line. Nothing overlaps.

Not captured: the other wizards. Existing tests that screenshot them weren't rerun.
