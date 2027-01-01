Run via Claude Opus 5.6 at high effort.

# Polish E2E tests debrief

The sample sheet tests now set up their workflow in one place, and the rest of them needed no change.

Commit: `a9636bd5f4b`. The implementation is unchanged. This is the second round. The [decisions of the first round](../1/polish_e2e_tests_debrief.md) stand.

## Changed

- **Workflow for the tests:** the file had two nearly equal workflows with a sample sheet input. The older test and the four new ones use the same one now. It has one column.

## Checked

- **Selectors:** all are in `navigation.yml`. The new test for pairs needed none of its own.
- **Waiting:** no sleeps.
- **The cell that is still open:** the test types a name and clicks **Import** without leaving the cell. Renaming a row uses the same helper to open and fill the cell.
- **Screenshots:** each of the four new tests takes one. The one of the automatic pairs shows both pairs with their names.

## Results

Run with Selenium and Chrome on a fresh build of the client, with both commits of this round: all 5 tests of `test_workflow_run_inputs.py` passed. Black and ruff pass. The accessibility check at the end of each test was switched off in this run. The other sample sheet and list builder tests were not run again, as nothing that they use was changed.
