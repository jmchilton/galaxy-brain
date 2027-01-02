# Values that a sample sheet's columns don't accept

Row K of the field guides' findings triage. From the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md):

**Finding 18, the grid doesn't use the validators of a column.** Evidence: [exploration 5](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-5/findings.md) of the guide `sample-sheet-rnaseq`, on `release_26.2` at `fe84c387a65`.

- The first draft of the guide's workflow had a validator that refuses an empty condition and one with a space beside it.
- With such a condition, the form says "Unknown error encountered while running your data import job, this could be a server issue or a problem with the upload definition..". The validator's own message appears nowhere. Everything typed in the grid is gone, and a sheet with 0 datasets stays in the history.
- "A reader would look for the fault in the server. So the validator is out again."

**Statements of other agents that were added to the row:**

| From | Statement |
| --- | --- |
| Finding 14, [exploration 2](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-2/findings.md) | A required text column can stay empty, with a green tick |
| [Row J's triage](../sample_sheet_empty_optional_cell/debrief.md) | A required number starts as 0, which looks like a real value |
| [Row J's triage](../sample_sheet_empty_optional_cell/debrief.md) | When the server refuses a value, the job has the reason but the form says "Unknown error". The sheet stays in the history as `new`, with a clock |
| [Row J's branch](../../../branches/active/sample_sheet_empty_optional_cells_26_2/implementation_debrief.md) | An optional yes or no cell that is left alone in a sheet of links is stored as "no". Its agents recommend no value |

The [debrief](debrief.md) says which of these hold, and why only some of them are in the proposal.
