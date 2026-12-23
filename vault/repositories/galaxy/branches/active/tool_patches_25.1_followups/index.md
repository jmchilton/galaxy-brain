---
upstream_base_branch: release_25.1
related_records:
  - galaxy/branches/tool_patches
  - galaxy/branches/tool_patches_block_unreadable_25_1
---

# Tool patches 25.1 follow-ups: unreadable checks, removal messages, shorter admin page

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:tool_patches_25.1_followups?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches_25.1_followups)

## Status

ON HOLD at `45fa8866f80`: don't open a PR. John rejects the unreadable-check behaviour (2026-12-23).

No PR yet; see [description](pr_description.md), [titles](pr_titles.md), [tags](pr_tags.md) and [polish debrief](polish_debrief.md).

Fork CI running at `45fa8866f80`; the only red at `290f8b79d1c` was an unrelated Selenium timeout.

## Decisions

- Follow-up to [#25233](https://github.com/galaxyproject/galaxy/pull/25233), from its review.
- John's position is the one in [his reply on #25233](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617) (2026-12-17, reaffirmed 2026-12-23): fail hard; a tool whose patch Galaxy can't fully read should not be usable. The branch does the opposite (sets the check aside and applies the ops). An agent got a "yes" to that on 2026-12-20 without pointing out that it contradicted his reply. Don't treat it as his decision, and don't publish `pr_description.md`, which says he changed his position.
- The admin page serves admins running a collection, not patch writers; don't grow it back (John, 2026-12-22). Patch-writer detail belongs in the tool-patches repository's `docs/format.md` ([tool-patches#2](https://github.com/galaxyproject/tool-patches/pull/2)).
- Only the Codex review and the polish were run. The test challenges, thermo-nuclear review, baseline refactor and scope evaluation were skipped by John's decision (2026-12-23).
- `tool_patches_api_25.1` merges from this branch: add commits on top; don't rebase, amend or force-push.

## Diagnosed CI reds

- Selenium `test_workflow_editor.py::TestWorkflowEditor::test_conditional_subworkflow_step` (`.b-tooltip` timeout): unrelated, intermittent on other branches too.
