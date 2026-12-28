---
upstream_base_branch: release_26.2
child_branches: workbook_wide_sheets_26_2
pr: 25538
pr_title: "[26.2] Fix workbook import dropping every row after a blank row"
---
# workbook_blank_rows_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/pull/25538)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2)

## Status

Status: `attention`. Head `313259f3ac3`, eight commits on `release_26.2`; all four of mvdbeek's review points are fixed, replies are drafted and not posted ([review 1](review_pushback_mvdbeek_1.md)). Alt: `workbook_blank_rows_26_2_alt_original_scope`.

PR [#25538](https://github.com/galaxyproject/galaxy/pull/25538) open, not draft; John approved opening it on 2026-12-26 at `381cb084ddf0c4ea986845e04df1440440120cf6`. mvdbeek approved it on 2026-12-28 at `4ded81ef590`, one commit before this head. No GitHub issue has been filed.

CI has not been checked at `313259f3ac3` yet. On the fork at `381cb084ddf`: 19 runs passed, two skipped (CWL conformance, Test Galaxy packages for Pulsar), and only macOS startup (run 51623531116) is red, diagnosed as unrelated: neither startup job got a macOS runner ("The job was not acquired by Runner of type hosted even after multiple attempts"), so both were cancelled with no steps run, and its client build job passed. Its failed jobs were rerun once on 2026-12-24. Client unit and lint ran at `ea7e4e18537`, whose client tree matches this head.

PR CI at `381cb084ddf`: only "Integration" 3.11 default 1 (run 51974678661) is red, unrelated and on base: `test_pulsar_embedded.py::test_tools` `[cat_default]` and `[collection_nested_default]`, `UnknownParameterTypeError: Unknown Galaxy parameter type file`. Both also failed on `release_26.2` at `97d38313876` and passed on its next two push runs, so they are intermittent. Failed job rerun once on 2026-12-26 at John's request.

Workbook import no longer stops silently at the first blank row. Blank rows are skipped, and a row with an identifier but no link is rejected by row number, in both the fetch and sample sheet parsers. Plan: [workbook_blank_rows](../../../../../projects/galaxy_field_guides/blockers/workbook_blank_rows.md).

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md)

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Re-scope](implementation_rescope_debrief.md) · [Research](brain_research.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · Alt: [original scope](alts/original_scope.md) · Round 1 hardening: [earlier_drafts/1/](earlier_drafts/1/)

## Decisions

- Base `release_26.2` at `fe84c387a65`, agreed with the sibling branch `workbook_numeric_cells_26_2`. The row loops were rewritten on 26.2 only, so an older base would conflict on merge-forward.
- This branch owns the row loops in both `_load_row_data` functions. The sibling converts cell values after the loops return. Since `313259f3ac3` the two conflict on one `typing` import line in `lib/galaxy/tools/fetch/workbooks.py`; keep both names.
- John decided on 2026-12-28 to ignore the text of Galaxy's generated instructions when looking for incomplete rows, and not to move the instructions.
- `workbook_wide_sheets_26_2` conflicts with `313259f3ac3` in `read_data_rows` and needs a rebase that keeps `ignored_texts`.
- Open for John:
  - The Excel reader uses openpyxl's private `Worksheet._cells`. The alt avoids it at the cost of a 1000-blank-row cutoff.
  - Rows holding only added metadata are skipped without a message.
  - Whether to backport to 25.1-26.1 as a separate branch.
  - Whether to file a GitHub issue first. The description opens without an issue number.
  - Two commits added in polish, each droppable on its own: the sample sheet wizard shows a rejected workbook's message (client), and the cells a short text line lacks are read as empty in fetch workbooks, where they used to break the wizard or raise `KeyError`.
  - A sheet with identifiers prefilled below the last link is now rejected whole until those rows are completed or cleared.
  - Text typed in the link column below a blank row is now read as a row.
