---
upstream_base_branch: release_26.0
related_records:
  - galaxy/issues/25617
  - galaxy/branches/issue_25633_paired_names_narrow_26_2
---
# Keep the pasted sample sheet form readable in narrow windows

- [Issue #25617](https://github.com/galaxyproject/galaxy/issues/25617)
- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:issue_25617_sample_sheet_narrow_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25617_sample_sheet_narrow_26_0)

## Status

READY at `315ab12a6d1`: re-scoped, re-hardened, then revised for step labels and a shared card rule (see [implementation_debrief.md](implementation_debrief.md)).

No PR yet.

CI running on the fork.

## Decisions

- Target `release_26.0`: the oldest supported release with the bug.
- Re-scoped to make every step of the sample sheet wizard fit an 800 px window. The issue's own proposal is kept as alt `issue_25617_sample_sheet_narrow_26_0_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- Card rows wrap in every wizard through one rule in `GenericWizard.vue` (John, 2026-12-30), though rows change at 1280 px with both side panels open.
