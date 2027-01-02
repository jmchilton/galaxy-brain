Screenshots successfully obtained.

All are from the three browser tests, with Playwright. The image files aren't committed here.

| File in `screenshots/` | Shows |
| --- | --- |
| `before_simple.png` | Without the fix: both table inputs hold `1: counts.tabular`, with a tick, and **Run Workflow** is open |
| `before_expanded.png` | Without the fix: both hold `2: results.tabular` |
| `before_landing.png` | Without the fix: a request sets `results`, and `counts` gets the same dataset |
| `workflow_run_repeated_dataset_simple.png` | Both are empty and required, a note says why, and **Run Workflow** is closed. `reads` is filled |
| `workflow_run_repeated_dataset_simple_chosen.png` | After the choice, the notes are gone and the workflow can run |
| `workflow_run_repeated_dataset_rerun.png` | A rerun has all three datasets back |
| `workflow_run_repeated_dataset_expanded.png` | The same in the expanded form |
| `workflow_run_repeated_dataset_expanded_refused.png` | The expanded form after a click on **Run Workflow**, which doesn't start it |
| `workflow_landing_dataset_not_repeated.png` | The request's dataset stays in `results`, and `counts` is empty |

- **The two simple forms differ in how they were opened:** the form was open before the uploads. Without the fix, it therefore stays on the first table.
- **The images without the fix** come from the failed tests, with the code of `release_26.2` and the tests of this branch.
- **For a PR**, `before_simple.png` and `workflow_run_repeated_dataset_simple.png` show the change best.
