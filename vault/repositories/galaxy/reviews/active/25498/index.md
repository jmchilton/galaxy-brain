# #25498 — Add a phone layout to the Galaxy UI

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25498) · [design doc (gist)](https://gist.github.com/mvdbeek/77942a3314b45d25c8f4fe0d68abb5d0) · Round 1: [findings](review_1_findings.yml) · [comment note](johns_review_1_comment_note.md) · [PR note](johns_review_1_pr_note.md) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25498_round_1_rev_1) · refactor assessments: [P2 3](round_1/refactor_p2_3_assessment.md), [P2 4](round_1/refactor_p2_4_assessment.md), [P2 5](round_1/refactor_p2_5_assessment.md) · Round 0 (superseded, unposted): [findings](review_0_findings.yml) · [default](initial_review.md) · [thermo](thermo_review.md) · [test challenges](test_challenges_review.md) · [risks](risks.md) · [learning galaxy](learning_galaxy.md) · [learning galaxy follow-up](learning_galaxy_followup_issue.md) · [branch](https://github.com/jmchilton/galaxy/tree/pr_25498_round_0_rev_0)

## Status

Round 1 on `1ba3d60718f` ready, not delivered: round 0's findings re-checked after dannon's review and the author's rebase, cut from 20 to five P2s + five P3s, all ten fixed on `pr_25498_round_1_rev_1` (`503f74884eb`, fork only), including structural refactors for P2 3–5 judged to improve the PR's structure; nothing run (worktree not bootstrapped), Prettier passes. Code added since round 0 (invocations list, stacked-table headers, `usePanelState`) was not reviewed.

PR open against `dev`; dannon commented 2026-12-23 (persisted panel state, docked chat, duplicate route push), mvdbeek reports all three addressed 2026-12-24.
