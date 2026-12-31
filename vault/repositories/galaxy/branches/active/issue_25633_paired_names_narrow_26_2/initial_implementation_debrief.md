# Initial implementation debrief

The paired list builder now keeps a pair's dataset names in view in a narrow grid. Two commits on top of `selenium_paired_list_swapped_26_2`, head `fb7142f5668`, on the `jmchilton` remote.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/issue_25633_paired_names_narrow_26_2/differential-review/snapshots/20261231T004526Z-implementation-fb7142f56686.json
  implementation @ fb7142f56686 vs selenium_paired_list_swapped_26_2 (merge-base ee5ddeca065a)
  first snapshot: 2 commits, 8 files, 25 hunks
```

## The issue's claims, checked in a browser

Headless Chromium, 1280 x 800, unmodified `release_26.2` at `445a341bf1d`, Upload panel open. The grid was 429 px wide here (399 px in the issue's Chrome), with columns of 162, 161, 52 and 52 px.

| Claim | Result |
| --- | --- |
| A pair shows neither name | Confirmed. The text has 20 px; the forward name starts 35 px past the cell's right edge. |
| A swapped row looks the same | Confirmed. Screenshots before and after the swap are identical in the cell. |
| Closing the panel doesn't help | Confirmed. The grid grows to 729 px and the columns stay at 162, 161, 52 and 52. |
| Reset, swap and unpair don't fit the columns again | Confirmed for all three. |
| Dragging the column wider shows the names | Confirmed. |
| Back and Next refits the columns and loses hand-made pairs | Confirmed: 275, 274, 89 and 89 px, with both datasets unpaired again. |

## What changed

- **Minimum widths.** The pair column gets 330 px, which leaves about 110 px for each name. The other columns get 125 px (65 px for Discard and Status). A grid narrower than that scrolls sideways.
- **Ellipsis and tooltip.** Each line of the cell is cut with "…" and carries the dataset's name as a tooltip. The old ellipsis rule was on the lines' flex parent, where it has no effect.
- **Refit on width change.** `useAgGrid` takes a `refitOnWidthChange` option, used by this builder only. Closing a side panel now spreads the columns over the new space. It stops once the user drags a column, because AG Grid's fit resets every column's width.

## Tests

- `test_build_paired_list_swapped` no longer closes the Upload panel, so it covers the narrow layout. Without the fix it fails on both backends ("the pair's forward dataset name is clipped out of view" under Playwright).
- New `test_build_paired_list_columns_fit_grid_width`: the columns are wider than the grid beside the Upload panel, and fill the grid after the panel closes.
- Unit tests for the cell (a baseline commit pins what it shows, then tooltips) and for the composable's refit rules.
- `test_collection_builders.py` passes under Playwright and under Selenium (14 tests each). Client type check, ESLint and Prettier are clean.

## Choices

- **Base.** Stacked on `selenium_paired_list_swapped_26_2`, whose workaround this removes and whose clipping assertion the tests use. It targets `release_26.2`.
- **Overlap with #25617's branch.** `READABLE_COLUMN_MIN_WIDTH` and three `minWidth` lines are copied word for word from `issue_25617_sample_sheet_narrow_26_0`, so the merge forward resolves to the same text.
- **Two screenshot tests still close the panel** (`auto_matched`, `manual_matched`), so their screenshots show whole names.

## The choice to look at

In a 400 px grid, List Identifier is partly out of view and Discard and Status are fully out of view until the user scrolls sideways. The issue proposed this. The alternative is a more compact pair cell.

## Environment

The temp volume (`/tmp`, a tmpfs with a per-user quota) filled up during the session with other sessions' scratch files. Tests ran with `TMPDIR` on the home volume.

Review: [subagents/normal_review.md](subagents/normal_review.md).
