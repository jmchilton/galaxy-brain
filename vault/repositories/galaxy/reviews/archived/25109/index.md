# #25109 — Bump vega from 5.30.0 to 6.2.0 in /client

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25109) · [default review](initial_review.md) · [risks](risks.md) · [upgrade viability](upgrade_viability.md) · [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25109_round_0_rev_0)

## Status

**Merged 2026-12-17 by jmchilton (`6de34c13087`), with our fixes; round 0 comment never posted. Archived 2026-12-28.**

Before that:

Round 0 review of `4a36c006ddd` (P1 1, combined vega 6.4 / vega-lite 6.5 / vega-embed 7.4 bump); fixes from `pr_25109_round_0_rev_0` plus a fresh `dev` merge pushed onto the PR head (`6de34c13087`) 2026-12-17; comment unposted.

PR open against `dev` (Dependabot), mergeable; CI pending on `6de34c13087` (Playwright storage test to confirm).

## Decisions

John asked for a `dev` merge pushed to the PR and an upgrade-viability study ([upgrade_viability.md](upgrade_viability.md)): viable, needs vega + vega-lite + vega-embed bumped together.

2026-12-17: John said no release note for this change and authorized pushing fixes to the PR to get it mergeable.
