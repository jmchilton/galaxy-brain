---
upstream_base_branch: release_26.2
pr: 25539
pr_title: "[26.2] Stop workbook import memory following sheet width"
---
# workbook_wide_sheets_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/pull/25539)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2)

## Status

[#25539](https://github.com/galaxyproject/galaxy/pull/25539) merged into `release_26.2` 2026-12-29 as `c484c93049e`; the rest of this section predates the merge.

Status: `ready`. Head `a65621d48fe`, three commits on `release_26.2` at `e05e65278e0`, the merge of the parent (#25538).

PR [#25539](https://github.com/galaxyproject/galaxy/pull/25539) open, not draft, approved by mvdbeek on 2026-12-28 at `c75c5e791bd`, before the rebase; the approval still stands on GitHub.

PR CI was queued at `a65621d48fe` when this was written and has not been checked.

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md)

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Normal review](subagents/normal_review.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md)

## Context

Makes workbook parsing memory follow the filled cells in mapped columns instead of rows times sheet width. Plan: [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md).

Follows [workbook_blank_rows_26_2](../workbook_blank_rows_26_2/index.md), merged 2026-12-28, which rewrote the readers this changes. `workbook_numeric_cells_26_2` is independent.

## Decisions

- John decided this is an ordinary memory bug, worked on in public; that decision covers this bug only.
- John chose the title "[26.2] Stop workbook import memory following sheet width" (`pr_title`) and the description's opening on 2026-12-26. The problem is in `release_26.2` already, so this is not presented as a follow-up to the parent.
- There is no GitHub issue. John has given no instruction about filing one.
- John had the `tracemalloc` ratio test dropped on 2026-12-28 after mvdbeek questioned it. Also dropped: the two tests counting openpyxl's private `_cells`, and the wide-sheet tests that repeated existing coverage. One wide `.xlsx` test stays. Nothing tests memory use now.
- Commit 2, naming the row values, saves most of the peak memory (601 MB to 353 MB on a 16,000 column, 2,000 row sheet). Commit 3 saves time (1.0 s to 0.3 s). The PR description used to call commit 2 a refactor with no behavior change.
- The hardening reports in this directory describe the tests as they were before this.
- Open for John:
  - Whether to file an issue for this, and for the follow-up below.
  - The Excel reader's private openpyxl `_cells` came with the parent; this branch adds no new use of it.
- Data fetch rows carry every column name, `None` where a text line is shorter than the header, following the parent's last commit. `read_data_rows` leaves those names out, as sample sheets expect, and the fetch caller fills them in.
- Follow-up, not on this branch: some data fetch header combinations make `parse()` raise an `AssertionError` or a pydantic `ValidationError` instead of a request error. The same on the parent.
