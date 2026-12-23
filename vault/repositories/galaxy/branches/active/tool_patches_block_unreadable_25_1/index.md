---
upstream_base_branch: release_25.1
pr: 25512
related_records:
  - galaxy/branches/tool_patches
  - galaxy/branches/tool_patches_25.1_followups
---

# Tool patches: don't load a tool whose security patch file Galaxy can't read

- [PR #25512](https://github.com/galaxyproject/galaxy/pull/25512)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches_block_unreadable_25_1)

## Status

Approved by John at `f5be6effea3` (2026-12-23); `814b4f58bc2` adds only a type fix in a test.

[#25512](https://github.com/galaxyproject/galaxy/pull/25512) is open against `release_25.1`, published without a Human Review section because there is no `human_review.md`.

CI is running at `814b4f58bc2`; the lint and package failures at `f5be6effea3` were the type error it fixes.

## PR material

- [Description](pr_description.md), [titles](pr_titles.md) and [tags](pr_tags.md)
- [Polish debrief](polish_debrief.md), with open questions
- [Checklist](pr_checklist.md), [Codex review](codex_review.md) and [independent review](subagents/independent_review_2026-12-23.md) (first commit only)

## Decisions

- Fail hard: when Galaxy can't read a tool's security patch file, the tool isn't usable (John, [2026-12-17 on #25233](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617), reaffirmed 2026-12-23). This replaces the opposite behaviour on `tool_patches_25.1_followups`.
- Galaxy doesn't start when it can't read a listed collection (John, 2026-12-23).
- Files that say they are `compat` or `python2to3` don't block (John, 2026-12-23).
- A `mismatch`, or a patch held back by a site limit, still leaves the tool loading unpatched.
- The opposite behaviour (skip the unreadable check, apply the ops) is reverted on every tool patch branch (John, 2026-12-23), and tool-patches#2 is closed. `galaxyproject/tool-patches` `main` still has it in its docs, lint, tests and vendored engine; that needs its own PR there.
