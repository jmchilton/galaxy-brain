# Initial implementation debrief

`test_build_paired_list_swapped` fails under Selenium because the pair's dataset names are clipped out of a narrow grid column, which Selenium counts as not displayed and Playwright does not. The branch closes the Upload panel before the builder opens, so the names have room. It is one commit, `924d773d688`, on `release_26.2`.

## Cause

Evidence: the debug artifacts of fork run [52727231952](https://github.com/jmchilton/galaxy/actions/runs/52727231952) (screenshot, DOM, stack trace), then a local Selenium run with Chrome for Testing 159 that measured the cell.

- The pairing works. The DOM has one row, `row-id="pair:…"`, with both names in it. The click, the row order and AG Grid's redraw are not involved.
- The test uploads through the Upload activity, which leaves its panel open. At the 1280 px test window the center panel is then 576 px wide and the builder's grid 399 px.
- The grid scales its columns to fit: Dataset(s) 149 px, List Identifier 150, Discard 49, Status 49.
- In the pair cell the drag handle, the swap and unpair buttons and the "FORWARD 1:" label come first. The name starts 197 px into a 149 px cell. Its container (`.text-container`, `overflow: hidden`) is 7 px wide.
- Selenium's displayed check treats an element fully clipped by an `overflow: hidden` ancestor as not displayed. Playwright's visible check ignores clipping. Both backends use the same 1280 px window.
- `test_build_paired_list_manual_matched` passes because it only waits for the unlink button to be present.
- Closing the panel after the grid exists does not help: the grid fits its columns once, when it is created, and they stay 149 px wide in a 699 px grid.

## Fix

- `navigation.yml`: `upload_activity.panel`, the Upload panel's root.
- `UsesUploadActivity.upload_activity_close()`: clicks the Upload activity and waits for the panel to go.
- The swap test calls it after selecting the datasets and before opening the builder. The grid is then about 700 px wide and the Dataset(s) column about 264 px, so the start of each name shows.

No timeout, sleep or assertion changed.

## This is also a real UI bug, not fixed here

A user with any side panel open in a 1280 px window (the Tools panel is open by default) sees a paired row with no dataset names: only "FC" and "RE". The names need a grid of about 580 px or more.

I did not fix it on this branch. At 399 px the names cannot fit beside two buttons in one row, so the fix is a design choice: let the grid scroll sideways with a wide minimum for the pair column, or rework the cell. The unmerged [`issue_25617_sample_sheet_narrow_26_0`](../issue_25617_sample_sheet_narrow_26_0/index.md) already adds minimum column widths to this grid on `release_26.0` and waits on a scope decision; a second change to the same columns here would conflict with it.

It is recorded as an incubating issue: [`paired_builder_pair_names_clipped`](../../../issues_incubator/incubating/paired_builder_pair_names_clipped/index.md). Once the cell is fixed, the `upload_activity_close()` call can go, and the test then guards the narrow layout under Selenium.

## Verification

- Fork, `release_26.2` at `445a341bf1d`, Selenium tests run [52807733946](https://github.com/jmchilton/galaxy/actions/runs/52807733946): the swap test is the only failure in its chunk (1 failed, 266 passed); the other chunk passed. The failure is on `release_26.2`, not only on `dev`.
- Local, Selenium, with the fix: `test_collection_builders.py` 13 passed.
- Local, Playwright, with the fix: the swap test passed.
- Fork run with the fix: [52814383871](https://github.com/jmchilton/galaxy/actions/runs/52814383871) on `f216675850c`, which differs from `924d773d688` only in a comment and a docstring. Still running when this was written.
- Upstream has no fix: no commit on `release_26.2` or `dev` touches the test after #25552, and no PR or issue mentions it.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/differential-review/snapshots/20261230T194515Z-implementation-924d773d688f.json
  implementation @ 924d773d688f vs origin/release_26.2 (merge-base 445a341bf1dc)
  first snapshot: 1 commit, 3 files, 3 hunks
```
