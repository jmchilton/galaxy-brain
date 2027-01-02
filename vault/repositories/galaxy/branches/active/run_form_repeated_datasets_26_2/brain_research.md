```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_same_dataset_several_inputs/debrief.md
    why: What was reproduced on which branches, the two places that pick the dataset, implementer traps, open overlapping PRs and John's open choices.
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_same_dataset_several_inputs/proposal.md
    why: Intended behavior and scope, including which values count as automatic and that tool forms stay unchanged.
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_same_dataset_several_inputs/reproduce_form.test.js
    why: Mounts the real simple and expanded run forms on a server's run data; a starting point for the red client test.
    load_when: Writing client tests.
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_same_dataset_several_inputs/reproduce_api.py
    why: Builds the workflows and history that show the repeated choice, for dataset and list inputs.
    load_when: Writing API tests or checking the fix against a server.
  - path: vault/research/Component - Implicit Dataset Conversion.md
    why: The dataset matcher offers convertible datasets, so inputs with different formats can start on the same item.
    load_when: Comparing the server's choices.
  - path: vault/projects/workflow_applications/RERUN_UX.md
    why: Table of run form routes, model, submit payloads and the style=run data; written for another feature and partly describes unmerged work.
    load_when: Finding your way through the two run forms.
  - path: vault/repositories/galaxy/branches/active/issue_24176_rerun_full_form_prefill/index.md
    why: The expanded form ignores rerun values without this unmerged dev branch, so "rerun values are kept" holds only for the simple form here.
    load_when: Testing or reviewing rerun behavior.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/index.md
    why: Unmerged 26.2 branch that also changes FormData.vue, including how it drops a selected value.
    load_when: Editing FormData.vue or checking for conflicts.
  - path: vault/repositories/galaxy/reviews/archived/24986/initial_review.md
    why: On dev, inputs with a default file start empty with a "Use default file" option, which this change must not disturb when merged forward.
    load_when: Handling default files or merging forward to dev.
  - path: vault/repositories/galaxy/branches/active/issue_20900_invocation_validation/index.md
    why: Open dev PR 25546 changes managers/workflows.py and how the simple form converts recorded and landing values.
    load_when: Landing and rerun values, or merging forward to dev.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: How to write the browser test; test_workflow_run.py already has tests that mention or work around the preselection.
    load_when: Writing or adjusting Selenium/Playwright tests.
research_requests:
  - vault/agents/gx_research/todo/workflow_run_form.md
```
