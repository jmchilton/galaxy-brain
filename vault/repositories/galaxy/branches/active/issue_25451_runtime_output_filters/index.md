---
upstream_base_branch: dev
blockers: galaxy/reviews/25260
related_records:
  - galaxy/issues/25451
---
# Decide runtime-dependent output filters at runtime, in mapping and the editor (#25451)

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:issue_25451_runtime_output_filters?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25451_runtime_output_filters)

## Status

Implemented 2026-12-17 at `80305c4ec41`, stacked on #25260's head `2920c747ec5` (which includes #25201); review and hardening in progress.

No PR.

No CI yet.

## Decisions

- Targets `dev`: builds on #25260 (open, base `dev`), and changes which outputs workflow steps and mapped tools create.
- Stacked on mvdbeek's #25260 (`pr_25260_head`); rebase onto `dev` once it merges. Its five commits aren't ours.
