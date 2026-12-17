---
upstream_base_branch: dev
blockers: galaxy/reviews/25260
child_branches:
  - issue_25451_declared_ext_filters
  - issue_25451_asserted_outputs
related_records:
  - galaxy/issues/25451
---
# Decide runtime-dependent output filters at runtime, in mapping and the editor (#25451)

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:issue_25451_runtime_output_filters?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25451_runtime_output_filters)

## Status

Implemented and reviewed 2026-12-17, stacked on #25260's head `2920c747ec5` (which includes #25201). The first hardening pass recommended expanding the scope, so the branch was [re-scoped](implementation_rescope_debrief.md); the original scope is kept as an [alt](alts/original_scope.md), and the first pass's debriefs are in `earlier_drafts/1/`. Re-hardened 2026-12-17; head `cb06441fb44`. **BLOCKED** on a decision: the second [scope evaluation](scope_evaluation.md) recommends one more small expansion (count run-form and API `parameters` overrides as unknown in mapped steps). See the [implementation debrief](implementation_debrief.md) for the decisions, and [addons](addons.md) for the two child branches. Screenshots and a Selenium run remain.

No PR.

No CI yet.

## Decisions

- Targets `dev`: builds on #25260 (open, base `dev`), and changes which outputs workflow steps and mapped tools create.
- Stacked on mvdbeek's #25260 (`pr_25260_head`); rebase onto `dev` once it merges. Its five commits aren't ours.
- Requested 2026-12-17 (John, via the gx-issues-af session): present this as a base plus two optional add-ons, each a child branch. Add-on A, [`issue_25451_declared_ext_filters`](../issue_25451_declared_ext_filters/index.md), decides `ext` filters from fixed declared formats. Add-on B, [`issue_25451_asserted_outputs`](../issue_25451_asserted_outputs/index.md), lets authors assert an output is present. The write-up and comparison are in [addons](addons.md) (2026-12-17); it recommends the base, B if per-output guarantees are wanted, and holding A. Don't edit the posted issue.
