---
upstream_base_branch: release_26.2
parent_branch: workbook_blank_rows_26_2
pr: 25539
pr_title: "[26.2] Stop workbook import memory following sheet width"
---
# workbook_wide_sheets_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/pull/25539)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2)

## Status

Status: `ready`. Head `c75c5e791bd`, three commits on `workbook_blank_rows_26_2` at `381cb084ddf`.

PR [#25539](https://github.com/galaxyproject/galaxy/pull/25539) open against `release_26.2`, not draft; John approved opening it on 2026-12-26 at `c75c5e791bd5d0a19538ea5f86b6e58bd477b9f7`. It shows the parent's four commits until [#25538](https://github.com/galaxyproject/galaxy/pull/25538) merges.

Fork CI on `c75c5e791bd`: 19 workflows passed, CWL conformance and the Pulsar packages test were skipped, and `macOS startup` (run 51623925974) is red but unrelated: neither startup job was given a macOS runner ("The job was not acquired by Runner of type hosted even after multiple attempts"), so no code ran, and the job did not fail in the base's last three runs. Its failed jobs were rerun once on 2026-12-24 and attempt 2 ended the same way, again with no runner; it is not to be rerun again on this head.

PR CI: only "Integration" 3.11 default 1 (run 51976738197) is red, unrelated and on base: `test_pulsar_embedded.py::test_tools[collection_nested_default]`, the same intermittent embedded Pulsar failure as on #25538 and on `release_26.2` at `97d38313876`. Failed job rerun once on 2026-12-26 at John's request.

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md)

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Normal review](subagents/normal_review.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md)

## Context

Makes workbook parsing memory follow the filled cells in mapped columns instead of rows times sheet width. Plan: [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md).

Stacked on `workbook_blank_rows_26_2`, which rewrote the readers this changes. That branch lands first and this follows it; `workbook_numeric_cells_26_2` is independent.

## Decisions

- John decided this is an ordinary memory bug, worked on in public; that decision covers this bug only.
- John chose the title "[26.2] Stop workbook import memory following sheet width" (`pr_title`) and the description's opening on 2026-12-26. The problem is in `release_26.2` already, so this is not presented as a follow-up to the parent.
- There is no GitHub issue. John has given no instruction about filing one.
- Merges cleanly with `workbook_numeric_cells_26_2` at `1da1c333ef8` in either order.
- Open for John:
  - A function-level `import tracemalloc` in the fetch workbook tests keeps the merge with `workbook_numeric_cells_26_2` clean. The alternative is a top-level import and a one-line conflict.
  - The memory test is a ratio of `tracemalloc` peaks with a bound of 1.5 (1.04 here, 3.24 on the parent), not a count of cells.
  - The two cell-count tests in the baseline commit pass on the parent, so they guard the parent's property. They could move to the parent.
  - The description links the parent's branch, not its PR #25538.
  - Whether to file an issue for this, and for the follow-up below.
  - The Excel reader's private openpyxl `_cells` is the parent's question; this branch follows whatever is decided there.
- Data fetch rows carry every column name, `None` where a text line is shorter than the header, following the parent's last commit. `read_data_rows` leaves those names out, as sample sheets expect, and the fetch caller fills them in.
- Follow-up, not on this branch: some data fetch header combinations make `parse()` raise an `AssertionError` or a pydantic `ValidationError` instead of a request error. The same on the parent.
