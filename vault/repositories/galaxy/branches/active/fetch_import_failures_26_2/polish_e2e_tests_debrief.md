Run via Opus 5.6 at inherited effort.

# Polish E2E tests debrief, third round

One problem found and fixed: with Selenium, every test that clears a grid cell of the data landing or the sample sheet before typing would have failed.

Commit: `5e0dac6de58`, on top of `cde60edca14`.

## The problem

- **Cause:** Selenium's `clear()` takes the focus away from the input. This branch makes both grids close an open cell when it loses focus. The input is then gone before the new text is typed. Playwright's `clear()` keeps the focus, so the Playwright runs passed.
- **Affected:** `test_edited_fetch_grid_cells_reach_request`, which is older than this branch, `test_failed_download_corrected_and_imported` and `test_collection_input_sample_sheet_corrected_after_failed_download`.
- **Confirmed** on a small page with the client's ag-grid and the same setting, in Chrome through Selenium, without Galaxy. `clear()` and then typing gives `StaleElementReferenceException`. With the fix's way of clearing, the text is typed, and a click on a button outside the grid saves the open cell before the button's handler runs.
- **Fix:** `ag_grid_edit_cell` uses the existing `wait_for_and_clear_aggressive_and_send_keys`, which empties the input without leaving it. `test_build_paired_list_auto_matched` uses the helper too.

## Read for other differences between the backends, none found

- The cell left open with `press_enter=False` and the click on **Import**, the leading space in the link, the tabs in the ChIP-seq tests, the text and count of the listed failures, disabled buttons and tooltips.

## Looked at and left

- **Selectors, waits, shared steps:** the branch's tests use `navigation.yml` only and add no sleeps. Nothing new to share.
- **The message for a missing link** has no browser test. The Vitest tests of the sheet cover it, and it needs nothing from a browser.

## Results

- **Playwright:** 6 passed in one run, with the fix: all four tests in `test_data_landing.py`, `test_collection_input_sample_sheet_corrected_after_failed_download` and `test_build_paired_list_auto_matched`. Two of the screenshots were looked at.
- ruff and black on the changed file: no errors.

## Not checked

- No Galaxy test was run with Selenium. The run at the end should include `test_build_paired_list_auto_matched`, as its helper changed.
- Firefox: it didn't start on this machine.
