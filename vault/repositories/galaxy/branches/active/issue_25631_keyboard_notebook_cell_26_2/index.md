---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues/25631
---
# Keyboard access out of notebook cells

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:issue_25631_keyboard_notebook_cell_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25631_keyboard_notebook_cell_26_2)

## Status

READY, head `8e75f2c0c6b`. Re-scoped once, to add the custom tool editor, and hardened. No PR yet. See the [implementation debrief](implementation_debrief.md).

## Scope

The notebook editor row of the issue (`CellCode.vue`), plus a hint for leaving the custom tool editor.

Base `release_26.2` at `30c72493f83`. One of three branches for [#25631](https://github.com/galaxyproject/galaxy/issues/25631): the others are [`issue_25631_keyboard_wizard_cards`](../issue_25631_keyboard_wizard_cards/index.md) and [`issue_25631_keyboard_workflow_editor_26_2`](../issue_25631_keyboard_workflow_editor_26_2/index.md).
