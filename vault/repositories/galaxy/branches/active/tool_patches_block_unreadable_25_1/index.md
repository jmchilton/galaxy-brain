---
upstream_base_branch: release_25.1
related_records:
  - galaxy/branches/tool_patches
  - galaxy/branches/tool_patches_25.1_followups
---

# Tool patches: don't load a tool whose security patch file Galaxy can't read

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:tool_patches_block_unreadable_25_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches_block_unreadable_25_1)

## Status

Implemented at `aa26691e1ea`; [independent review](subagents/independent_review_2026-12-23.md) done and its main findings fixed.

No PR yet.

Fork CI started at `aa26691e1ea`.

## Decisions

- Fail hard: when Galaxy can't read a tool's security patch file, the tool isn't usable (John, [2026-12-17 on #25233](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617), reaffirmed 2026-12-23). This replaces the opposite behaviour on `tool_patches_25.1_followups`.
- Agent's choice, for John to confirm: files that say they are `compat` or `python2to3` don't block.
- Not covered, open for John: a `mismatch`, a patch held back by a site limit, and a whole collection Galaxy can't read still leave tools loading unpatched.
