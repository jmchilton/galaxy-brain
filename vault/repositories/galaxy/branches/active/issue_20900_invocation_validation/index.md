---
upstream_base_branch: dev
pr_title: "Check workflow inputs, batches and landing requests before invoking"
---
# issue_20900_invocation_validation

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:issue_20900_invocation_validation?expand=1) · [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_20900_invocation_validation)
- **PR draft:** [description](pr_description.md) · [titles](pr_titles.md) · [tags](pr_tags.md) · [checklist](pr_checklist.md)

## Status

`branches_ready_for_final_review`: rebased onto dev `7a37cb6d63d` and polished on 2026-12-26, head `cc84804f6e8`.

No PR.

Fork CI on `cc84804f6e8` was still running at hand-off, with no failures yet.

Validates workflow run requests before creating histories (#20900). Standing branch: [standing record](../../../../../agents/gx_standing/standing_branches/issue_20900_invocation_validation/index.md).

## Decisions

- John, 2026-12-26: one PR against `dev`, no split and no separate baseline branch, with the scope as implemented. This replaces the 2026-10-16 "do not PR as-is" note.
- Left out, possible follow-ups: `requires_materialization` per batch entry, and replacing commits with flushes so that step state is computed once (decisions 3 and 4 in the [implementation debrief](implementation_debrief.md)).

Questions for John:

1. A number for a text input, and `"yes"`, `"on"` or `1` for a boolean, run on dev and now get a 400. Is that the strictness you want, or should these be converted?
2. Rerunning an old invocation that recorded such a value would also get a 400 until it is retyped, going by the run form's code. Should the form convert recorded values?
3. A text input that takes its options from a connected tool accepts any string. Should it be checked too?

## Notes

- Polishing: [polish debrief](polish_debrief.md) · [rebase onto dev](rebase_reconciliation.md) · [review of the rebase](subagents/rebase_review_debrief.md) · [scripts behind the measurements](scripts/)
- Hardening: [implementation debrief](implementation_debrief.md) · [scope evaluation](scope_evaluation.md) · [baseline refactor](baseline_refactor.md) · [test challenge](test_challenges_debrief.md) · [performance](performance_challenges_debrief.md) · [Codex review](codex_review.md) · [thermo-nuclear review](thermo_nuclear_review.md)
- Background: [the eight merged extractions and earlier history](tracking_history.md) · [split candidates](remaining_split_candidates.md) · [poster](poster/poster.svg) ([sources](poster/SOURCES.md), [recommendations](poster/branch_recommendations.md)) · drafts [1](earlier_drafts/1/implementation_debrief.md), [2](earlier_drafts/2/implementation_debrief.md)
