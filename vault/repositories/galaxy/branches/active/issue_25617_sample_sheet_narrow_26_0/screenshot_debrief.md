Screenshots successfully obtained.

Retaken on Playwright with the code in `315ab12a6d1`. The `narrow` ones are from `test_pasted_sheet_layout_narrow_window`, in an 800 x 900 window with the history panel open. `between_side_panels` is from `test_steps_fit_between_side_panels`, at 1010 x 900 with the tool panel open too. The files are in `screenshots/`, which isn't committed.

| File | Shows |
| --- | --- |
| `sample_sheet_wizard_narrow_source.png` | Numbered steps on three rows, source cards in one column |
| `sample_sheet_wizard_narrow_workbook.png` | The three workbook cards stacked |
| `sample_sheet_wizard_narrow_paste_box.png` | The paste box inside its step |
| `sample_sheet_wizard_narrow_table.png` | The table with full sample names |
| `sample_sheet_wizard_narrow_options.png` | Type, reference and collection name on their own rows |
| `sample_sheet_wizard_between_side_panels.png` | Step labels on two lines inside the wizard. Wrapped labels are centered, so they don't line up with "Fill sheet", which fits on one line |
| `upload_wizard_narrow_source.png` | The upload wizard's source cards stacked, 800 px, history open |
| `upload_wizard_narrow_workbook.png` | Its three workbook cards stacked, same window |
| `upload_wizard_1280_source_without_rule.png` | Before the card rule: 1280 px with both panels open, about one letter per line |
| `upload_wizard_1280_source.png` | The same window with the rule |

The two 1280 px ones come from a throwaway measurement, not a committed test.

On Selenium, scrollbars take up some of the width, so the search icon beside Type and the Reference menu move to a second line. Nothing overlaps.

Not captured: the export and list wizards. They were measured, see the implementation debrief.
