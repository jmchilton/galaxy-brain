---
upstream_base_branch: release_26.0
related_records: galaxy/issues/25617
---
# Keep the pasted sample sheet form readable in narrow windows

- [Issue #25617](https://github.com/galaxyproject/galaxy/issues/25617)
- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:issue_25617_sample_sheet_narrow_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25617_sample_sheet_narrow_26_0)

## Status

Re-scoped and re-hardened at `5ec731861ff`, then revised at `29241de4bf3` so step labels wrap; BLOCKED on a scope decision (see [implementation_debrief.md](implementation_debrief.md)).

No PR yet.

CI running on the fork.

## Decisions

- Target `release_26.0`: the oldest supported release with the bug.
- Re-scoped to make every step of the sample sheet wizard fit an 800 px window. The issue's own proposal is kept as alt `issue_25617_sample_sheet_narrow_26_0_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- Open: make card rows wrap in every wizard, or ship as is.
