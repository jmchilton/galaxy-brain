# #25347 — [26.2] Use the same client authentication for OIDC token refresh as for login

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25347) · [default review](initial_review.md) · [test challenges](test_challenges_review.md) ([debrief](test_challenges_debrief.md)) · [risks](risks.md) · [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [review-branch PR](https://github.com/martenson/galaxy/pull/34) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25347_round_0_rev_0)

## Status

**Merged 2026-12-28 by mvdbeek (`25485ac7312`), after the author merged our fixes (martenson/galaxy#34). Archived 2026-12-28.**

Before that:

Round 0 review of `74f698a401d` delivered 2026-12-17: approved, with fixes for one P1, two P2s and two P3s offered as [martenson/galaxy#34](https://github.com/martenson/galaxy/pull/34) from `pr_25347_round_0_rev_0`.

PR open against `release_26.2`; no failing CI checks. Review branch CI green, including the new Keycloak test, apart from fork-only failures (release script on stale fork `master`; macOS startup cancelled).
