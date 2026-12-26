Screenshots successfully obtained.

Run by the coordinator (Fable 5.2) and not a subagent: the machine was at load 25-45 for most of the session, and the screenshots came out of the real-browser check that needed the same servers. No E2E test was added or changed, so nothing here is a recorded test screenshot. They are in `screenshots/` (gitignored), taken in headless Chromium against this worktree's own Galaxy and Vite at `f7d2a113764`.

| File | Shows |
|---|---|
| `workbook_icon_wizard.png` | Rule Based Data Import with the upload icon in the title |
| `workbook_icon_after_upload.png` | After clicking the icon and choosing `workbook_example_1.tsv`: the rule builder step with the workbook's three mappings |
| `workbook_icon_dragover.png`, `bp24113_workbook_icon_dragover.png` | The icon highlighted while a file is dragged over it |
| `workbook_icon_after_drop.png` | After dropping a filled `.xlsx` on the icon: the rule builder step with its row |
| `bp24113_paired_row_buttons.png` | List of pairs builder: the swap and unpair buttons in a paired row, and the remove button |
| `bp24113_after_unpair.png` | After Unpair: two unpaired rows |
| `bp24113_after_remove.png` | After Remove on the first row: one row left |
| `bp24113_after_swap.png` | After Swap: the row looks unchanged |
| `bp24113_after_swap_then_unpair.png` | After Swap then Unpair: two unpaired rows and the pair still present |
| `dataset_source_copy_uri.png` | Dataset details: the Copy URI button with its tooltip |

Things to look at:

- In `bp24113_paired_row_buttons.png` the FORWARD and REVERSE labels are cut off at a 1280 px window. I did not take the same picture on unmodified 26.2, so I can't say whether the buttons made that worse.
- The last two paired-list pictures show a bug in the builder that the working swap button now reaches; see the implementation debrief.

Not captured: the history export copy button, the object store filter's remove button, and the Hide Attribute buttons in the person and organization forms.
