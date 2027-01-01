# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/empty_list_identifier_becomes_none/debrief.md
    why: "What was reproduced, the ways an empty cell arises, why the parser and server stay unchanged, which rows to name, Apply Rules, and the unchecked Collection Name column."
  - path: vault/repositories/galaxy/issues_incubator/incubating/empty_list_identifier_becomes_none/proposal.md
    why: "The approach to implement: check rows after the rules, name rows by link and position, count spaces and missing cells as empty, don't block Apply Rules."
  - path: vault/repositories/galaxy/issues_incubator/incubating/empty_list_identifier_becomes_none/reproduce_rule_builder.test.js
    why: "Runs the builder's own computed checks and request building without rendering; written for Vitest on 26.2, so it needs porting to Jest on 25.1."
    load_when: Writing the client unit tests.
  - path: vault/repositories/galaxy/branches/active/issue_24532_user_deletion_refusal_25.1/implementation_debrief.md
    why: "Client setup and Jest on release_25.1: yarn, not pnpm; the vue-demi failure after --ignore-scripts; galaxy-bootstrap picks the wrong versions."
    load_when: Running client tests, or if every Jest test fails with hasInjectionContext.
  - path: vault/repositories/galaxy/branches/merged/issue_24469_collection_build_reset_selection_25.1/implementation_debrief.md
    why: "release_25.1 has no Playwright backend; its E2E tests were run with Selenium and Chrome."
    load_when: Running the E2E test.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: "The Import button is a GButton, disabled only by aria-disabled, so Selenium's is_enabled() and assert_disabled() see it as enabled; written against newer code."
    load_when: Asserting in E2E or Jest tests that Import is disabled.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/index.md
    why: "The other open branch changing RuleCollectionBuilder.vue, on release_26.2; the two will meet when merged forward."
    load_when: Before the git merge-tree check and when reviewing merge-forward.
  - path: vault/repositories/galaxy/branches/merged/selenium_apply_rules_nest_menus/implementation_debrief.md
    why: "Driving the rule builder's mappings and rules from E2E tests; built on 26.2, and its assert_rule_builder_source helper isn't on 25.1."
    load_when: Writing the E2E test.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: "Test classes, smart components and waits; check upload and helper names against the 25.1 code."
    load_when: Writing or reviewing the E2E test.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How navigation.yml selectors and parameterized targets resolve.
    load_when: Adding a selector for the builder's alert.
research_requests:
  - vault/agents/gx_research/todo/rule_builder_apply_rules.md
```
