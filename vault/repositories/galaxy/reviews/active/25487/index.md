# PR #25487 — Add workflow loops

https://github.com/galaxyproject/galaxy/pull/25487 (mvdbeek, draft, base `dev`)

Worktree: `~/projects/worktrees/galaxy/pr/25487`

## Status

Informal design pre-review only (2026-12-21, head `5dd764559155`). No formal round yet; not in `MY_REVIEWS.md`. Nothing posted.

## Informal design review

Code read, not run. Slides: https://claude.ai/artifact/S21J1EtFZ4GhX3Xp6ipfxe — detail doc: https://claude.ai/artifact/AKyMDsUBEskQnEK9uirxvA

- [Q1: loop `when` vs conditional `when`](informal/q1_when_semantics.md) — degrades naturally; keep CWL syntax.
- [Q2: subworkflow mapping (#23676), editor vs runtime](informal/q2_subworkflow_mapping.md) — syntax independent; mapped loop is a second execution model; editor doesn't type `all_iterations`.
- [Q3: `when` syntax, tool state (#25002, gxformat2#306)](informal/q3_when_syntax_tool_state.md) — neutral for `tool_state`; widens unmarked inputs; settle `scope: step` first.
- [Q4–Q6: map-over, inner conditionals, pick value](informal/q4_q6_mapping_conditionals_pickvalue.md) — mostly consistent; loop `pickValue` duplicates the module.

Related: [#25002 review](../25002/index.md), `vault/agents/gx_standing/standing_branches/subworkflow_mapping/index.md`.
