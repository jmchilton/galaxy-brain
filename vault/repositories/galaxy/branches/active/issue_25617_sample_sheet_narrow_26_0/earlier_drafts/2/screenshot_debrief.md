Screenshots successfully obtained.

From `test_pasted_sheet_layout_narrow_window` on Playwright, in an 800 x 900 window with the history panel open. The files are in `screenshots/`, which isn't committed.

| File | Shows |
| --- | --- |
| `sample_sheet_wizard_narrow_source.png` | Numbered steps on three rows, source cards in one column |
| `sample_sheet_wizard_narrow_workbook.png` | The three workbook cards stacked |
| `sample_sheet_wizard_narrow_paste_box.png` | The paste box inside its step |
| `sample_sheet_wizard_narrow_table.png` | The table with full sample names |
| `sample_sheet_wizard_narrow_options.png` | Type, reference and collection name on their own rows |

On Selenium, scrollbars take up some of the width, so the search icon beside Type and the Reference menu move to a second line. Nothing overlaps.

Not captured: the other wizards. Existing tests that screenshot them weren't rerun.
