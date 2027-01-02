Run via Claude Opus 5.6 at medium effort.

The browser tests now check every sample in the sheet before they import it, pick their dataset by its id, and share the code that opens the form (`639955017e5`).

## What changed

| Where | Change | Why |
| --- | --- | --- |
| `test_sample_sheet_tables.py` | Compares the identifier, condition and replicate of all three samples with the cells of the sheet | It only waited for one cell. A screenshot from before that wait showed no sheet at all |
| `test_sample_sheet_tables.py` | Fills the text area with the existing `set_element_value` | It had its own script for this |
| `test_sample_sheet_tables.py` | Waits for the import as long as for other jobs | The message only appears once the job is over, and the default wait is for quick requests |
| `test_sample_sheet_tables.py` | Takes a screenshot of the sheet that was filled from a dataset | This test had none |
| `framework.py` | New `workflow_run_open_sample_sheet_source`: opens the form and goes on to the chosen source | The same steps were in several tests |
| `test_workflow_run.py` | The test that starts from a list of pairs uses it | |
| `navigation.yml` | `dataset_selection` takes the id of the dataset | It matched every row of the dialog |
| `navigation.yml` | The branch's three lines are now at the end of `sample_sheet` | Next to `paste_table_textarea` they conflicted with a neighbouring branch |

The tests had no sleeps and no selectors of their own. The form needed no new markers.

## Left as it is

- **Two tests in `test_workflow_run.py` and one in `test_workflow_run_inputs.py`** still open the form themselves. One takes a screenshot on the way. Neighbouring branches change the other two.
- **`fetch_import_failures_26_2` renames `grid_cell` to `cell`,** and its `column_name` to `column_identifier`. Git doesn't report this as a conflict. Whichever branch merges second has to change one line, in `_assert_sheet_shows_samples`.

## Checks

- The two tests of this branch and the changed one in `test_workflow_run.py` pass with Playwright. Selenium wasn't run.
- During that run, the worktree also had unfinished changes to how the form reads pasted tables, from parallel work.
- A trial merge with each of the three neighbouring branches has no conflicts in `navigation.yml` or the browser tests.
