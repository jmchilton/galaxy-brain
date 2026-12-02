# Galaxy #25131 — Clear error for unresolvable column specs in dynamic options

[PR #25131](https://github.com/galaxyproject/galaxy/pull/25131) · author bernt-matthias · base `dev` · worktree `~/projects/worktrees/galaxy/pr/25131`

Better `ValueError` for unresolvable `<options>` filter column specs + warning on unconfigured data table. Commits 2–3 (`86565b816f5`, `9f8b46e0478`) also defer named-column resolution for unconfigured `from_data_table` tables (extending mvdbeek's `03f40d1a00d` data_meta deferral from #24798) — tools that used to fail loading now load with empty options; filters pass `add_value` rows through.

**Latest status — 2026-12-01:** round 0 review on `9f8b46e0478bb2015cec6c85023b3e7dab4d7205` ready, unposted (three P2s + four P3s; four fixed on `pr_25131_round_0_rev_0` @ `d2d51fadd57`, pushed to fork only, not into PR). Risk F1 (`tool=None` AttributeError) filtered as pre-existing; dropped from `risks.md`.

Round 0: [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [default](initial_review.md) · [test challenges](test_challenges_review.md) ([debrief](test_challenges_debrief.md)) · [risks](risks.md)

**Archived 2026-12-02:** PR merged 2026-12-02 (by jmchilton). Tracking ended on merge; round 0 review was never posted.
