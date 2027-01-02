Screenshots successfully obtained.

The image files aren't committed here.

| File in `screenshots/` | Shows |
| --- | --- |
| `before_1_chosen.png` | Without the fix: the user has chosen dataset 5 |
| `before_2_replaced.png` | Without the fix: another job has finished, and its output is in the field, with a tick and no message |
| `after_2_kept.png` | With the fix, the same steps as in `before_2_replaced.png`: dataset 5 is still chosen |
| `workflow_run_keeps_older_dataset.png` | With the fix: a new dataset arrived, and the field still has the older one |
| `workflow_run_expanded_keeps_older_dataset.png` | The same after a switch to the expanded form |
| `workflow_run_tool_step_keeps_older_dataset.png` | The same in a tool step |
| `workflow_run_landing_older_dataset.png` | A landing request opens with the older dataset that it names |
| `workflow_rerun_older_dataset.png` | A rerun opens with its original dataset |
| `workflow_run_chosen_dataset_deleted.png` | The chosen dataset was deleted: its name stays, a message says so, and the run is blocked |
| `workflow_run_tool_step_dataset_in_other_history.png` | The user went to another history: the field looks empty and says why |

- **The two images without the fix** come from the triage's script on `release_26.1`, and `after_2_kept.png` from the same script on this branch. The others come from the three browser tests of this branch, with Playwright.
- **The PR description uses** `before_2_replaced.png`, `after_2_kept.png` and `workflow_run_chosen_dataset_deleted.png`.
