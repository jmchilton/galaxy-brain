```yaml
documents:
  - path: vault/research/Component - E2E Tests - Writing.md
    why: SeleniumIntegrationTestCase, the selenium_test and playwright_only decorators, and helper conventions for the two new tutorial-mode tests.
    load_when: Writing, running or reviewing the integration_selenium tests.
  - path: vault/repositories/galaxy/issues_incubator/incubating/gtn_webhook_proxy_probe_always_passes/raw.md
    why: Original symptom, which GTN proxies were checked for JSON, and the existing test that failed before the fix.
  - path: vault/agents/_shared/GX_PROCESS_POLISH_E2E_TESTS.md
    why: Bar the new tests must meet (navigation.yml selectors, waits not sleeps, screenshots for sole coverage of a component).
    load_when: Writing the tests and again at E2E polish.
  - path: vault/projects/playwright/training_findings/26.2/faqs/galaxy/tutorial_mode.md
    why: User-level behaviour the GTN FAQ promises for tutorial mode (open, click outside to close, tool buttons only when proxied).
    load_when: Deciding what the tests assert or checking the gtn.md wording.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How navigation.yml targets are defined and used, if the overlay, iframe or unavailable message need selectors.
    load_when: Adding selectors for the new tests.
  - path: vault/research/Component - Worktree Bootstrapping.md
    why: Venv, client and Playwright setup and test environment variables; this worktree has no .venv or node_modules.
    load_when: Before the first test or browser run.
research_requests:
  - vault/agents/gx_research/todo/e2e_ci_server_setup_and_interception.md
```
