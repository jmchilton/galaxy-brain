Screenshots successfully obtained.

Taken by the branch's own keyboard tests, on Playwright except where noted. The files are in `screenshots/`, which isn't committed.

| File | Shows |
| --- | --- |
| `history_export_format_card_focused.png` | RO-Crate focused while Compressed TGZ is selected (Selenium) |
| `history_export_destination_card_focused.png` | The only destination, selected and focused, with the ring outside its border |
| `sample_sheet_source_card_focused.png` | "An Existing Collection" focused while "Pasted Table" is selected |
| `sample_sheet_collection_dialog_name_focused.png` | A collection focused in the selection dialog |
| `upload_data_library_row_focused.png` | A data library focused in its table |
| `upload_remote_files_folder_focused.png` | A folder focused in the remote files table |

## Focus ring

- **Cards:** 2px, with a 2px gap outside the border. The first shots showed no visible ring on a selected card, because it was drawn on the border in the same blue. That is fixed in `0fe75c6c231`, and the card shots are retaken with the fix.
- **Tables:** the ring surrounds the name cell, not the row. In the selection dialog the name is the only column, so it looks like the whole row.

## Oddities

- `history_export_format_card_focused` is taken while the borders are still changing color (0.15s) after the click on TGZ. On Playwright RO-Crate still looks selected, so the Selenium shot is used. Its TGZ border isn't fully blue yet either.
- The RO-Crate logo is missing from every shot of that card. It is loaded from researchobject.org, and the address works. The branch doesn't change that markup. Not checked on `dev`.

No other existing shot is included: the ones looked at show no layout change.
