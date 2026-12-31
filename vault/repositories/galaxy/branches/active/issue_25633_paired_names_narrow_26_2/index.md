---
upstream_base_branch: release_26.2
parent_branch: selenium_paired_list_swapped_26_2
related_records:
  - galaxy/issues/25633
  - galaxy/branches/selenium_paired_list_swapped_26_2
  - galaxy/branches/issue_25617_sample_sheet_narrow_26_0
---
# Show a pair's dataset names in a narrow paired list builder

- [Issue #25633](https://github.com/galaxyproject/galaxy/issues/25633)
- [Open PR](https://github.com/galaxyproject/galaxy/compare/jmchilton:galaxy:selenium_paired_list_swapped_26_2...jmchilton:galaxy:issue_25633_paired_names_narrow_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25633_paired_names_narrow_26_2)

## Status

Implemented and hardened by `gx_workhorse`: READY for review. Head `f8cc6419c18`. See [implementation_debrief.md](implementation_debrief.md).

No PR.

No CI yet.

## Decisions

- Target `release_26.2`: the pair cell's buttons (#25552) and `test_build_paired_list_swapped` start there, and the cell and builder differ a lot on older releases.
- Stacked on `selenium_paired_list_swapped_26_2`: this branch drops that branch's close-the-Upload-panel workaround from the swap test and reuses its clipping assertion.
- Not stacked on `issue_25617_sample_sheet_narrow_26_0` (`release_26.0`): it copies that branch's `READABLE_COLUMN_MIN_WIDTH` constant word for word. The two still conflict when merged forward, in `useAgGrid` and the four grids: that branch's `minWidth` lines are covered by `FLEXED_COLUMN_DEFAULTS` here, and its `resize()` calls have nothing left to call.
- Columns flex (`initialFlex`) instead of being fitted once. A refit on every width change is kept as the alt `refit_on_resize`.
- Re-scoped after the first scope evaluation to flex the sample sheet, collection sheet and data landing grids too. The builder-only branch is the alt `original_scope`.
