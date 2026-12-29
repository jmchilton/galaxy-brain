---
pr: 24349
upstream_base_branch: release_26.1
---
# issue_24328_data_table_mismatch_26.1

- [PR #24349](https://github.com/galaxyproject/galaxy/pull/24349)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_24328_data_table_mismatch_26.1)

## Status

[#24349](https://github.com/galaxyproject/galaxy/pull/24349) merged into `release_26.1` 2026-11-09 as `f72accc0bdc`; the rest of this section predates the merge.

Rebased onto `release_26.1` (`1bb6a59dd7d`) and dannon review 1 addressed; head `89ceb312242` (mypy cast fix). Alts: `issue_24328_data_table_mismatch_26.1_alt_original_scope`, `issue_24328_data_table_mismatch_26.1_alt_skip_at_startup`. Worktree: `~/projects/worktrees/galaxy/branch/issue_24328_data_table_mismatch_26.1`.

[#24349](https://github.com/galaxyproject/galaxy/pull/24349) approved by dannon at `7811fe4b0ca`; [reply](https://github.com/galaxyproject/galaxy/pull/24349#issuecomment-6720303630) and synced description posted 2026-11-08, awaiting dannon's ack before merge.

CI on `89ceb312242` green (2026-11-01); clean dry merge with `release_26.1` `1f3b0a8e7a8`, PR unit tests pass there.

Fixes [#24328](https://github.com/galaxyproject/galaxy/issues/24328): installing IUC `data_manager_fetch_index_maf` leaves Galaxy unable to start (`indexed_maf_files` column mismatch with core).

[PR description](pr_description.md) · [dannon review 1](review_pushback_dannon_1.md) · [PR titles](pr_titles.md) · [PR tags](pr_tags.md) · [Polish debrief](polish_debrief.md) · [Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Re-scope](implementation_rescope_debrief.md) · [Normal review](subagents/normal_review.md) · [Re-scope review](subagents/rescope_review.md) · [Test challenges](test_challenges_debrief.md) · [Codex review](codex_review.md) · [Thermo-nuclear review](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Halt-at-startup review](subagents/halt_at_startup_review.md) · Alts: [original scope](alts/original_scope.md), [skip at startup](alts/skip_at_startup.md) · Earlier drafts: [1/](earlier_drafts/1/), [2/](earlier_drafts/2/)

## Decisions

- Base `release_26.1` (John): the install-time `DataTableColumnMismatch` guard lands in 26.1; 26.0 has the same startup crash but different install code.
- Startup halts with an actionable `ConfigurationError` rather than skipping the conflicting shed table (John); skip version kept as alt.
- Galaxy pieces only: startup error, stop `reset_tool_data_tables` wiping the live registry, typed merge error. The core vs IUC `indexed_maf_files` name collision is tools-iuc's to resolve; not filed.
- Re-scope took round 1 items (2)+(3); declined (1) moving `reset_tool_data_tables` on a release branch.

## CI Diagnosis (`950b374198a`, 2026-11-01)

- Related, fixed in `89ceb312242`: mypy `arg-type` on `StubApp` in `test/unit/app/test_tool_data_table_startup.py` (Python linting, Test Galaxy packages 3.10/3.14).
- Unrelated: `CONVERTER_archive_to_directory` (Converter tests 3.10), no traceback, far from data tables; not rerun, new push retriggers CI.
- Unrelated (on base): Selenium `test_library_contents.py::test_import_dataset_from_history` timeout; fails on `release_26.1`.
- CWL conformance: setup/skip failure, no failed job.
