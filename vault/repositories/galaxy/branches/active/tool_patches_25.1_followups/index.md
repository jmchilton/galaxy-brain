---
upstream_base_branch: release_25.1
related_records:
  - galaxy/branches/tool_patches
  - galaxy/branches/tool_patches_block_unreadable_25_1
pr_title: "[25.1] Tool patch follow-ups: clearer removal mismatches, shorter admin page"
---

# Tool patches 25.1 follow-ups: removal messages, shorter admin page

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:tool_patches_25.1_followups?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches_25.1_followups)

## Status

At `30521c1fda6`: the rejected unreadable-check behaviour is removed; what's left waits for John's read-through.

No PR yet; see [description](pr_description.md), [titles](pr_titles.md), [tags](pr_tags.md) and [polish debrief](polish_debrief.md).

Fork CI started at `30521c1fda6`.

## Decisions

- Follow-up to [#25233](https://github.com/galaxyproject/galaxy/pull/25233), from its review.
- John's position is the one in [his reply on #25233](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617) (2026-12-17, reaffirmed 2026-12-23): fail hard; a tool whose patch Galaxy can't fully read should not be usable. This branch did the opposite until `30521c1fda6` reverted it at his request (2026-12-23). `tool_patches_block_unreadable_25_1` has the behaviour he wants. Whichever of the two merges second needs its `tool_patches.md` changes reconciled.
- The admin page serves admins running a collection, not patch writers; don't grow it back (John, 2026-12-22). Patch-writer detail belongs in the tool-patches repository's `docs/format.md`.
- Only the Codex review and the polish were run, both before the revert, so `codex_review.md`, `pr_checklist.md`, `polish_debrief.md` and `differential-review/` describe the old diff. The test challenges, thermo-nuclear review, baseline refactor and scope evaluation were skipped by John's decision (2026-12-23).
- `tool_patches_api_25.1` merges from this branch: add commits on top; don't rebase, amend or force-push.

## Diagnosed CI reds

- Selenium `test_workflow_editor.py::TestWorkflowEditor::test_conditional_subworkflow_step` (`.b-tooltip` timeout): unrelated, intermittent on other branches too.
