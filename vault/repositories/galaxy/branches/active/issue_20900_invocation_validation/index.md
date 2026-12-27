---
upstream_base_branch: dev
pr_title: "Check workflow inputs, batches and landing requests before invoking"
pr: 25546
---
# issue_20900_invocation_validation

- [#25546](https://github.com/galaxyproject/galaxy/pull/25546) · [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_20900_invocation_validation)
- **PR draft:** [description](pr_description.md) · [titles](pr_titles.md) · [tags](pr_tags.md) · [checklist](pr_checklist.md)

## Status

`author_work`: head `986e42418a2`; John approved opening the PR on 2026-12-26.

Draft [#25546](https://github.com/galaxyproject/galaxy/pull/25546) is open against `dev`.

CI on `986e42418a2` has just started.

Validates workflow run requests before creating histories (#20900). Standing branch: [standing record](../../../../../agents/gx_standing/standing_branches/issue_20900_invocation_validation/index.md).

## Decisions

- John, 2026-12-26: one PR against `dev`, no split and no separate baseline branch, with the scope as implemented. This replaces the 2026-10-16 "do not PR as-is" note.
- John, 2026-12-26: a rerun that worked before must keep working. Recorded and landing request values are now converted ([rerun check](rerun_check.md)).
- John, 2026-12-27: a `list:list:paired` sent to a `list:list` input is correctly rejected; fix the test that did it, not the check.
- Left out, possible follow-ups: `requires_materialization` per batch entry, and replacing commits with flushes so that step state is computed once (decisions 3 and 4 in the [implementation debrief](implementation_debrief.md)).

Questions for John:

1. A number for a text input, and `"yes"`, `"on"` or `1` for a boolean, run on dev and now get a 400. Is that the strictness you want, or should these be converted?
2. A text input that takes its options from a connected tool accepts any string. Should it be checked too?

## CI

- The workflow framework red on `1f94349848d` (`nested_over_list_paired_or_unpaired_1`) was a wrong test, not a bug in the check: it sent a `list:list:paired` to an input declared `list:list`. `986e42418a2` gives that case its own workflow. The suite passes locally (93).
- Unrelated reds on `1f94349848d`: tool framework (fork and PR) and two `test_allow_uri_if_protocol_*` API tests (PR) got 503s from raw.githubusercontent.com; two BioBlend tool shed tests got 504s from the Tool Shed.

## Notes

- Polishing: [polish debrief](polish_debrief.md) · [reruns and landing links](rerun_check.md) · [rebase onto dev](rebase_reconciliation.md) · [review of the rebase](subagents/rebase_review_debrief.md) · [scripts behind the measurements](scripts/)
- Hardening: [implementation debrief](implementation_debrief.md) · [scope evaluation](scope_evaluation.md) · [baseline refactor](baseline_refactor.md) · [test challenge](test_challenges_debrief.md) · [performance](performance_challenges_debrief.md) · [Codex review](codex_review.md) · [thermo-nuclear review](thermo_nuclear_review.md)
- Background: [the eight merged extractions and earlier history](tracking_history.md) · [split candidates](remaining_split_candidates.md) · [poster](poster/poster.svg) ([sources](poster/SOURCES.md), [recommendations](poster/branch_recommendations.md)) · drafts [1](earlier_drafts/1/implementation_debrief.md), [2](earlier_drafts/2/implementation_debrief.md)
