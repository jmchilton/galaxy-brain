```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/extraction_unticked_input_takes_name/debrief.md
    why: What was reproduced, the naming choice left to the implementer, and the reproducing Vitest and dev-based sketch patch beside it.
  - path: vault/repositories/galaxy/branches/active/extract_next_followups/index.md
    why: "Draft PR #24225 changes the same form for the same release and will need reconciling."
    load_when: Checking for overlap and merge conflicts.
  - path: vault/repositories/galaxy/branches/active/extract_next_followups/earlier_drafts/2/codex_review.md
    why: "On that PR, a card can list several outputs under one name, and the form's duplicate check was changed to count one name per card."
    load_when: Reviewing how the change combines with #24225.
  - path: vault/projects/history_markdown/EXTRACT_STEP_LABELS_PR.md
    why: Input names and tool step labels share one namespace, and the server rejects duplicates rather than renaming them.
    load_when: Deciding which names count as taken.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: How to write a browser test, if one is added to test_workflow_extraction.py.
    load_when: Adding the browser test.
research_requests:
  - vault/agents/gx_research/todo/workflow_extraction.md
```
