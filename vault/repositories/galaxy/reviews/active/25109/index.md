# #25109 — Bump vega from 5.30.0 to 6.2.0 in /client

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25109) · [default review](initial_review.md) · [risks](risks.md) · [upgrade viability](upgrade_viability.md) · [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25109_round_0_rev_0)

## Status

Round 0 review of `4a36c006ddd` (local merge of `dev` into PR head `a0ca9518280`) ready, unposted (one P1; fixed on `pr_25109_round_0_rev_0` via combined vega 6.4 / vega-lite 6.5 / vega-embed 7.4 bump, fork only).

PR open against `dev` (Dependabot), conflicting on GitHub; CI unit tests + Playwright storage test failing. Merge commit `4a36c006ddd` not pushed to the PR branch (push blocked; John to push).

## Decisions

John asked for a `dev` merge pushed to the PR and an upgrade-viability study ([upgrade_viability.md](upgrade_viability.md)): viable, needs vega + vega-lite + vega-embed bumped together.
