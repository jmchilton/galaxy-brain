Run via claude-fable-5-2.

**Recommendation: expand, modestly and on the test side only (scope B below).** Add a check to `_assert_pair_in_row` that works on both backends and fails when a pair's name is fully clipped by its cell, and move the upload, select and close-panel steps of the three manual-pairing tests into one helper. Do not add a client fix: no small change shows the names in a 399 px grid without hiding other columns or redesigning the cell. That stays with the incubating issue `paired_builder_pair_names_clipped`.

Nothing was run for this evaluation; it is from reading the code, the debriefs and the measured numbers. The branch is under 100 lines, so there is no decomposition section.

## A. As implemented

One selector, `upload_activity_close()`, and one call in `test_build_paired_list_swapped` so the builder opens in a 699 px grid.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the failure at its cause, with evidence</li><li>12 lines, no client change, merges cleanly into `dev`</li><li>Verified on both backends</li></ul> | <ul><li>The names are guarded only by Selenium, which runs weekly and on dispatch (`selenium.yaml`), not on PRs. The PR backend, Playwright, cannot see this failure</li><li>The helper has one caller</li><li>The sibling screenshots still show "FO" / "RE" in place of names</li></ul> |

## B. Recommended: clipping check on both backends, and one helper for the manual-pairing tests

1. `_assert_pair_in_row` also asserts, through `execute_script`, that each name starts inside its grid cell (name's left edge before the right edge of its closest `.ag-cell`). `assert_label_within_its_column` in `upload_activity_helpers.py` is the precedent.
2. `_upload_and_select_unmatched_fastas()` next to the existing upload helpers: uploads the two unmatched files, selects them, closes the Upload panel, returns the names. Used by `test_build_paired_list_manual_matched`, `test_build_paired_list_show_original` and `test_build_paired_list_swapped`. The workaround comment lives there once.

| Pros | Cons |
| --- | --- |
| <ul><li>The Playwright PR job now fails when the names are clipped, so the two backends agree on this test. This is the gap that let #25552 merge the test red under Selenium</li><li>When the cell is fixed, dropping the close call makes the test guard the narrow layout on PRs, not only on Tuesdays</li><li>`upload_activity_close()` gets three users through one helper; the `collection_builder_paired_list_manual_match` screenshot shows names</li><li>Closes the helper recommendation left over from `backport_24113_icon_listeners_26_2`</li><li>Still a test fix plus test infrastructure; about 30 more lines</li></ul> | <ul><li>Edits two tests that pass today; they need a run on both backends</li><li>The check is specific to AG Grid cells, not a general visibility rule</li></ul> |

<details><summary>Details</summary>

- Prove the check: with the close call removed, the swap test should fail under Playwright at the new assertion (name starts 48 px past the cell edge), and pass with it.
- Keep `wait_for_text` first, so the Selenium behaviour is unchanged.
- `test_build_paired_list_auto_matched` and `test_build_paired_unpaired_list` use the same cell with a panel open, so their screenshots are clipped too. Closing the panel there is optional; the screenshots are not referenced by any docs in the repository. I would leave them, so that some tests keep exercising the default narrow layout.

</details>

## C. Client fix for the names at 399 px, on this branch

Give the Dataset(s) column a minimum width (about 330 px), the other columns minimums too, so the grid scrolls sideways; add per-line "…" and a tooltip; drop the close call from the test.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes what users see</li><li>Few lines</li><li>The test then guards the real layout</li></ul> | <ul><li>330 + 125 + 65 + 65 = 585 px in a 399 px grid: Discard and Status, and most of List Identifier, go off screen in the default layout (Tools panel open). It trades one hidden thing for another, and Status carries the duplicate and needs-pairing warnings</li><li>Without minimums on the other columns the fit squeezes List Identifier to about 40 px, so the change has to repeat what `issue_25617_sample_sheet_narrow_26_0` does to the same lines on `release_26.0`, which is blocked on a scope decision</li><li>AG Grid does not render columns that are scrolled out of view, so tests that touch Discard or Status may break</li><li>Needs a look in a browser and a design choice; not a small fix</li></ul> |

<details><summary>Details</summary>

The arithmetic leaves no small option. Before the name come the drag handle (51 px), two buttons (68 px) and the label (78 px): 197 px. The fitted column is 149 px. Smaller or stacked buttons and no label still leave about 75 px, so a cell-only change is a redesign of the row. A larger default width for Dataset(s) (say 400) gives a 219 px column and about three visible letters: enough to turn Selenium green, not enough for a user.

</details>

## D. Fit the columns again when the grid's width changes

One line in the builder (`@grid-size-changed="resize"`) or in `useAgGrid.ts` for all five grids.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes "closing the panel doesn't help", which is a clear bug</li><li>The test could close the panel at any point</li></ul> | <ul><li>Does not fix the cause: at 399 px the names stay hidden</li><li>Overrides column widths a user has dragged, on every resize</li><li>Belongs with the column minimums, which are designed in C and in the #25617 branch (it edits `useAgGrid.ts` too)</li><li>Untried</li></ul> |

Not recommended here. It is the one client piece that could ride along if John wants a client change on this branch.

## E. Suite-wide detection of Selenium and Playwright visibility differences

Make the Playwright driver's `wait_for_visible` reject fully clipped elements, or run this file under Selenium on PRs.

| Pros | Cons |
| --- | --- |
| <ul><li>Would catch every case like this one</li></ul> | <ul><li>Changes the meaning of every visibility wait in the suite; unknown number of new failures; not a release branch change</li><li>Selenium on PRs is a CI cost decision for upstream</li></ul> |

Not recommended. B gets the value for this test; the research request `e2e_backend_differences` is the place for the general question.

## Contract

Nothing to remove: the branch is already the minimum that fixes the test.
