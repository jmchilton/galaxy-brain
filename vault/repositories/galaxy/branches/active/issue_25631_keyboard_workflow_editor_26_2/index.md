---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues/25631
---
# Keyboard access to workflow steps and Connect output

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:issue_25631_keyboard_workflow_editor_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25631_keyboard_workflow_editor_26_2)

## Status

BLOCKED on a scope decision, head `8c9ae6843f1`: also keep the focus when a step's settings are maximized or minimized? It can ship without. Re-scoped once, to move the focus with the settings, and hardened. No PR yet. See the [implementation debrief](implementation_debrief.md).

## Scope

The two workflow editor rows of the issue (`Node.vue`, `ConnectionMenu.vue`), plus keeping the focus near the step being edited. #25498 (open, `dev`) also changes both files.

Base `release_26.2` at `30c72493f83`. One of three branches for [#25631](https://github.com/galaxyproject/galaxy/issues/25631): the others are [`issue_25631_keyboard_wizard_cards`](../issue_25631_keyboard_wizard_cards/index.md) and [`issue_25631_keyboard_notebook_cell_26_2`](../issue_25631_keyboard_notebook_cell_26_2/index.md).
