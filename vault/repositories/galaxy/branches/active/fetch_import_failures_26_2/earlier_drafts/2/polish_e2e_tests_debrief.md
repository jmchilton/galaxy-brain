Run via Opus 5.6 at inherited effort.

# Polish E2E tests debrief, second round

The browser tests needed almost nothing this time: one screenshot of a link being corrected was added, and one docstring reworded.

Commit: `87aa4f67978`, on top of `5374bc805d0`.

## Changes

- **Screenshot:** `test_collection_input_sample_sheet_corrected_after_failed_download` now takes `workflow_run_sample_sheet_link_corrected`, before **Import** is clicked. It shows the failure message with the corrected link typed in, in a cell that is still open. No screenshot showed editable links before.
- **Docstring** of `ag_grid_edit_cell`: says more clearly what `press_enter=False` is for.

## Looked at and left

- **Selectors:** the tests this branch adds or changes use `navigation.yml` only.
- **Waits:** the branch adds no sleeps. `test_collection_input_sample_sheet_chipseq_example_from_uris` has an older one before **Import**. The branch changes only the data entry helper of that test, so it stays.
- **`_chipseq_data_entry`:** the three tabs per row match the editable columns of a paired sheet (two links and the identifier), and the comment says so. If the count were wrong, the check of the resulting table would fail.
- **Shared steps:** the ChIP-seq test and `_fill_sample_sheet_in_run_form` both paste links into the wizard. The ChIP-seq test takes screenshots between those steps, so a shared helper would save little.
- **DOM and client:** nothing more to mark or refactor for these tests.

## Results

- **Playwright:** the changed test passes (1 passed, first run). The new screenshot was looked at.
- ruff and black on both files: no errors.

## Not checked

- Selenium. That pass comes later.
- The other browser tests were read, not run. They didn't change in this step.
