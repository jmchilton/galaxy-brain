```yaml
documents:
  - path: vault/repositories/galaxy/issues/queued/25631/proposal.md
    why: "Planned keydown/repeat/Space handling and the single focusable step control."
  - path: vault/repositories/galaxy/branches/active/fix_markdown_cell_menu_focus/implementation_debrief.md
    why: "Lessons on Enter/Space activation across focus moves: which event fires the click and how a held or released key re-triggers controls."
    load_when: "Changing ConnectionMenu key handling."
  - path: vault/repositories/galaxy/issues/queued/25631/raw.md
    why: "Observed behaviour (finding 13), including the Enter-twice workaround through the node body."
    load_when: "Writing regression tests."
  - path: vault/repositories/galaxy/reviews/active/25498/index.md
    why: "#25498 (open, dev) rewrites ConnectionMenu and edits Node.vue; points to its findings and review branch."
    load_when: "Keeping the change small and planning the merge forward."
  - path: vault/research/Component - Workflow Editor Terminals.md
    why: "What ConnectionMenu lists and toggles (validInputTerminals, connect, disconnect)."
  - path: vault/research/Component - E2E Tests - Writing.md
    why: "Smart component, key press and axe conventions."
    load_when: "Extending test_workflow_editor.py."
research_requests:
  - vault/agents/gx_research/todo/client_keyboard_accessibility.md
```
