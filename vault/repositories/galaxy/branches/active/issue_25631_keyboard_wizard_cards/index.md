---
upstream_base_branch: dev
related_records:
  - galaxy/issues/25631
---
# Keyboard access to wizard cards, selection dialogs and clickable tables

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:issue_25631_keyboard_wizard_cards?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25631_keyboard_wizard_cards)

## Status

READY, head `0fe75c6c231`. Re-scoped once, to every clickable table, and hardened. No PR yet. See the [implementation debrief](implementation_debrief.md).

## Scope

The wizard cards row, the export wizards' cards and the collection dialog row of the issue, plus the rows of every other clickable `GTable`. On `dev` because it builds on #24055 and `SelectionList.vue`, which aren't in `release_26.2`.

Base `dev` at `e5a2d71a4f2`. One of three branches for [#25631](https://github.com/galaxyproject/galaxy/issues/25631): the others are [`issue_25631_keyboard_notebook_cell_26_2`](../issue_25631_keyboard_notebook_cell_26_2/index.md) and [`issue_25631_keyboard_workflow_editor_26_2`](../issue_25631_keyboard_workflow_editor_26_2/index.md).
