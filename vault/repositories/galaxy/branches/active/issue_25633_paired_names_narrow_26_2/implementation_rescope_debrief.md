# Re-scope debrief

The first scope evaluation recommended a modest expansion: three other grids fit their columns once, as the paired list builder did, and the flex design fixes them with a few lines each.

## What changed

- `useAgGrid` exports `FLEXED_COLUMN_DEFAULTS` (`initialFlex: 1`, `minWidth: 125`) and no longer calls `sizeColumnsToFit` by default. It no longer returns `resize`.
- `PairedOrUnpairedListCollectionCreator`, `FetchGrid` (data landing), `SampleSheetGrid` and `DisplayCollectionAsSheet` spread those defaults. `RuleGrid` is untouched: it sizes columns to their content with its own function.
- In the builder, the pair column takes twice the spare width, and Discard and Status went from 65 to 100 px so their headers read.
- E2E: `assert_ag_grid_columns_fill_width`, `ag_grid_columns_and_viewport_width` and `close_toolbox` in `navigates_galaxy.py`; new `test_sample_sheet_columns_follow_grid_width` and `test_fetch_grid_columns_follow_grid_width`, which close the tool panel and assert the columns fill the wider grid.

The original scope is the alt `issue_25633_paired_names_narrow_26_2_alt_original_scope` (`de2328ced87`).

## Checks

- Playwright: 32 passed across the builder, collection sheet, data landing, rule builder and sample sheet tests. Selenium: 31 of the same 32 passed; the one failure was the dragged-width test's own arithmetic in Selenium's narrower window, fixed and passing on both.
- vitest 543 passed (Collections, Landing, RuleBuilder, Form). vue-tsc clean.
- `git merge-tree` with `origin/dev` and `origin/release_26.2`: clean.
- Normal review: [subagents/rescope_review.md](subagents/rescope_review.md).

## For John to look at

- The three extra grids now have a 125 px column minimum, ahead of #25617's branch, which adds the same minimum on `release_26.0`. A data landing with several checkbox columns scrolls sideways sooner than before.
- Merging forward to `dev`, `FetchGrid` ends up with `dev`'s `minWidth: 100`; that line and its comment can go.
- No new baseline tests: the two new E2E tests are single tests in existing files, and fail on the base by design.
