---
upstream_base_branch: release_26.2
pr: 25540
pr_title: "[26.2] Fix Excel workbook imports failing on numeric sample names"
---
# Read numeric, date and boolean cells as text in Excel workbook imports

- [Open PR](https://github.com/galaxyproject/galaxy/pull/25540)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2)
- [PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md)
- [Implementation debrief](implementation_debrief.md) · [Scope evaluation](scope_evaluation.md) · [Re-scope debrief](implementation_rescope_debrief.md)
- [Test challenges](test_challenges_debrief.md) · [Codex review](codex_review.md) · [Thermo-nuclear review](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md)

## Status

Status: `ready`. Head `1da1c333ef8`, hardened and polished.

PR [#25540](https://github.com/galaxyproject/galaxy/pull/25540) open against `release_26.2`, not draft; John approved opening it on 2026-12-26 at `1da1c333ef840ba3b98e35578695e316b4d4f722`.

CI (fork push runs on `jmchilton/galaxy`) on `1da1c333ef8`: 19 runs pass after one rerun; "macOS startup" is still red because no macOS runner was acquired on either attempt, so its startup test has not run on this branch.

PR CI: two reds, both failed fetches from `raw.githubusercontent.com`; failed jobs rerun once on 2026-12-26.

## CI reds on `1da1c333ef8`

- **"macOS startup" (run 51623919029): unrelated, never ran.** Both startup jobs were cancelled with "The job was not acquired by Runner of type hosted even after multiple attempts"; the build-client job passed. No test ran, so nothing failed in it. The rerun (attempt 2) ended the same way; it is not rerun again on this SHA.
- **"Toolshed tests" (run 51623919036): unrelated, looks flaky.** One of 563 tests failed, on Python 3.15 standalone only: `test_shed_repositories.py::TestShedRepositoriesApi::test_reset_on_repository`, `assert 0 == 1`. It passed on 3.11 standalone and on both API jobs of the same run, and the branch changes no file under `lib/tool_shed`. The rerun (attempt 2) passed.
- **PR "Tool framework tests" 3.11 always (run 51978569345): unrelated, network.** One test, `select_from_url/0.1.0-0`: its select options come from `raw.githubusercontent.com` and arrived empty (`cannot read property 'chrom_info' of null`). Not failing on the base.
- **PR "Test Galaxy packages" 3.15 (run 51978569122): unrelated, network.** One test, `test_predictions_match_tensorflow`: 503 `Backend.max_conn reached` downloading a model from `raw.githubusercontent.com`. Not failing on the base.

## Open for John

- **Should an empty optional `int`, `float` or `boolean` cell in a text file read as empty?** The [scope evaluation](scope_evaluation.md) recommends it (one line in `_typed_column_value`, a docstring sentence and a test). It is not on the branch. Today such a cell is `""` and is rejected when the collection is created, the same as on `release_26.2`; the description says so.
- **Nobody has opened a generated template in Excel, LibreOffice or Google Sheets.** The Text format is asserted on the written workbook only. The PR is open without that check; decide whether the template commit stays if it can't be done before merge.
- **No GitHub issue exists**, so the description opens with a plain "Fix ..." line and no issue number.
- Whether to add a sample sheet parse API test; only the fetch route has one.

## Context

Implements [workbook_numeric_names](../../../../../projects/galaxy_field_guides/blockers/workbook_numeric_names.md), a blocker for the workbook import field guide.

Sibling branch `workbook_blank_rows_26_2` fixes rows dropped after a blank row from the same base commit, and `workbook_wide_sheets_26_2` is its child. The sibling owns the row loops in both `_load_row_data` functions; this branch owns cell value conversion and does not edit inside those loops. The two are independent PRs on `release_26.2` and merge cleanly in either order. A `0` in the first cell of a row (the identifier of an existing-collection workbook) still ends the sheet until the sibling lands.

Alt: `workbook_numeric_cells_26_2_alt_original_scope` at `ef5e3212105`, described in [alts/original_scope.md](alts/original_scope.md).

`backup_before_polish` in the worktree points at `f92b1ceaa69`, the head before polishing rewrote history.
