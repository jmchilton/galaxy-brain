Run via Claude Opus 5.6.

# Screenshot debrief

Screenshots successfully obtained. All four come from the new browser tests in `test_workflow_run_inputs.py`, with a fresh build of the last commit. No test or style had to be changed for them.

| Screenshot in `screenshots/` | What it shows |
| --- | --- |
| `workflow_run_sample_sheet_numbered_identifiers.png` | **Two files with the same name** are `quant` and `quant_2` in the sheet |
| `workflow_run_sample_sheet_repeated_identifiers.png` | **Import refused.** Two samples are called `control`. The message gives the name and both links, and the history is still empty |
| `workflow_run_sample_sheet_automatic_pairs.png` | **Numbered samples.** Four files of `s_12` and `s_22` became two pairs, named after their samples |
| `workflow_run_sample_sheet_uploaded.png` | **An uploaded sheet with a column of file names.** The identifiers are the ones from the sheet |

## Could be better

- **The message covers the lower right corner** and goes away by itself, as all messages of this form do.
- **Long links are cut off** in the sheet, so finding the rows that the message names can mean widening the column. The name in the message helps.

## Without a picture

- **A sheet with a missing name.** It's the same kind of message. A component test checks the text.
- **The form before the change.** Two samples of one name looked normal there, and one was lost later.
- **The list builders.** They look the same, and only the pairs differ for some names.
