```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/tool_panel_stale_after_toolshed_install/raw.md
    why: "Repro and root cause (which toolStore caches go stale). Its target (dev) predates the release_26.2 extraction, and its admin_toolshed_uninstall helper is not in this commit."
    load_when: "Reviewing the fix, evaluating scope, or writing the PR description."
  - path: vault/projects/playwright/training_findings/26.2/topics/admin/faqs/install_tool.md
    why: "The UI flow the fix serves, and local-run traps: shed tool conf ordering (else installs land in test/functional/tools) and .loc files left under tool-data/shed."
    load_when: "Running test_admin_toolshed or installing from the Tool Shed for screenshots."
  - path: "vault/research/Component - E2E Tests - Writing.md"
    why: "E2E conventions, wait types (SHED_SEARCH, REPO_INSTALL) and test decorators."
    load_when: "Test challenge and E2E polish of test_admin_toolshed and admin_toolshed_install."
  - path: "vault/research/Component - E2E Tests Smart Components.md"
    why: "navigation.yml component system, parameterized selectors and SmartTarget waits, for the new admin.toolshed selectors."
    load_when: "E2E polish or review of navigation.yml changes."
  - path: vault/repositories/galaxy/branches/merged/script_setup_polling_unmount/pr_description.md
    why: "How useResourceWatcher behaves in the sibling Toolshed install monitor (superseded responses, dispose on unmount); RepositoryDetails/Index.vue hooks invalidate() into that watcher. Merged, and in this branch's base."
    load_when: "Reviewing the status-transition check in refreshRepositoryStatus, or performance challenges on polling."
  - path: vault/repositories/galaxy/branches/merged/tool_open_tool_shed_ids/review_followup_2026-10-15.md
    why: "Opening Tool Shed tools by full GUID in E2E tests (the fix is in this base), pinned real-shed fixtures, and red/green evidence expected for browser tests."
    load_when: "Challenging the tool_open step of test_admin_toolshed."
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: "John's 2026-12-27 decision: harden and polish one branch at a time, and hold this PR until test_admin_toolshed passes on 26.2."
    load_when: "Deciding final status and PR hold."
research_requests: []
```
