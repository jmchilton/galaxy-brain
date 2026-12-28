# #25497 — Fix mulled container platform for biocontainers

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25497) · [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [default](initial_review.md) · [thermo](thermo_review.md) · [test challenges](test_challenges_review.md) · [test sketch](test_challenges_sketch.py) · [risks](risks.md) · [learning](learning_galaxy.md) · [research follow-up](learning_galaxy_followup_issue.md) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25497_round_0_rev_0)

## Status

Round 0 review on `bd433667f41` ready, not delivered: three P1s, four P2s and four P3s, all but P1 2 (arm64 hosts, a design question) fixed on `pr_25497_round_0_rev_0` (`2b0e2b6db0f`, fork only).

PR open against `dev` (bernt-matthias); CI failing on mypy errors from the PR. 2026-12-23: mvdbeek posted a review overlapping ours (arm64 hosts, a manifest request per tag, mypy); bgruening would change the quay.io manifests and not fix this in Galaxy; afgane wants a 26.2 backport if it merges.
