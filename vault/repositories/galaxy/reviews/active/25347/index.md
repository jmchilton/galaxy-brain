# #25347 — [26.2] Use the same client authentication for OIDC token refresh as for login

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25347) · [default review](initial_review.md) · [test challenges](test_challenges_review.md) ([debrief](test_challenges_debrief.md)) · [risks](risks.md) · [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25347_round_0_rev_0)

## Status

Round 0 review of `74f698a401d` ready, unposted (one P1, two P2s, two P3s after John's trim; all fixed on `pr_25347_round_0_rev_0`, fork only).

PR open against `release_26.2`; no failing CI checks. Review branch CI green, including the new Keycloak test, apart from fork-only failures (release script on stale fork `master`; macOS startup cancelled).
