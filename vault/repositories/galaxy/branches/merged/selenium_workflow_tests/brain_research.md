```yaml
documents:
  - path: vault/repositories/galaxy/branches/merged/workflow_open_exact_title/implementation_debrief.md
    why: Design and known limits of `_workflow_card_named` (which commits 1-2 change), and why it waited for every title to contain NAME; it left the colon-free search commit (7i) out.
    load_when: Implementing or reviewing commits 1 and 2, or any by-name workflow helper.
  - path: vault/projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md
    why: "Records 7i (commit 1 here) as gxui-only, seen on 26.2 to open colon titles without it; dev's WorkflowList now skips the search on an invalid `key:value`, so re-check red/green rather than rely on either."
    load_when: Deciding whether commit 1 belongs, scope evaluation and the final debrief.
  - path: vault/projects/playwright/faqs_26_2.yaml
    why: The source commits' findings and red checks (grep workflows_publish, workflows_report_view, workflows_download, workflows_hide_intermediate_steps, workflows_parameter_set_runtime); per-FAQ notes are under training_findings/26.2/faqs/galaxy/.
    load_when: Comparing with the source branch, or looking for further workflow UI gaps to expand into.
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: Which test groups are still to be extracted, so expansions don't take another group's tests.
    load_when: Scope evaluation and handoff.
  - path: vault/repositories/galaxy/branches/merged/workflow_editor_connection_helpers/implementation_debrief.md
    why: "`EditorNodeReference`, `workflow_editor_node` and the editor helper conventions that the output eye and runtime toggle helpers build on."
    load_when: Implementing or reviewing the editor helpers and tests.
  - path: vault/repositories/galaxy/branches/merged/workflow_editor_run_cancel/implementation_debrief.md
    why: The editor marked a just-opened workflow as unsaved and caused a cold-start flake; relevant to tests that assert changes then save.
    load_when: Debugging or reviewing editor save assertions.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How navigation.yml selectors, `${_}` scoping and parameterized SmartTargets resolve.
    load_when: Adding or reviewing navigation.yml entries.
  - path: vault/research/Component - Invocation Graph View.md
    why: Invocation tabs, including that Report and Export stay disabled until the invocation is terminal.
    load_when: Implementing or reviewing the Report tab test.
  - path: vault/research/Component - Workflow Format (.ga).md
    why: Saved shape of `HideDatasetAction` post job actions and `RuntimeValue` tool state that the editor tests assert.
    load_when: Reviewing or extending the editor tests.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: GButton/GLink rendering and how v-g-tooltip blanks a native title, which matters for title-based selectors on card and editor buttons.
    load_when: Hardening selectors.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Decorators, populators for API setup, waits and test placement; its helper appendix is partly stale.
    load_when: Reviewing test structure.
  - path: vault/repositories/galaxy/branches/merged/selenium_workflow_preview_import_26.2/implementation_debrief.md
    why: Workflow preview, import and published-list coverage already added.
    load_when: Scope expansion.
  - path: vault/repositories/galaxy/branches/active/selenium_upload_history_tests/implementation_debrief.md
    why: The sibling extraction's choices (test hooks, stock tour updated in the same commit) and its shared edits to navigates_galaxy.py and navigation.yml.
    load_when: Hardening, and keeping the two branches independent.
research_requests:
  - vault/agents/gx_research/todo/workflow_list_and_sharing_ui.md
```
