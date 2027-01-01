# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/optional_pair_lone_file_dropped/proposal.md
    why: "The intended naming and refusals, and one step for links and datasets at any depth, a lone `paired_or_unpaired` included. The server check it proposes is not in this branch."
  - path: vault/repositories/galaxy/issues_incubator/incubating/optional_pair_lone_file_dropped/debrief.md
    why: "Why the form's rename never ran, what fails for history datasets, choices left open, and nearby open branches."
  - path: vault/repositories/galaxy/issues_incubator/incubating/optional_pair_lone_file_dropped/reproduce_rule_builder.test.js
    why: "Gets the builder's request for lone files from its own methods without rendering; runs under Jest on 25.1 once the vitest import is removed."
    load_when: Writing the client unit tests.
  - path: vault/repositories/galaxy/branches/active/rule_builder_empty_identifiers_25_1/implementation_debrief.md
    why: "Unmerged 25.1 change to the same component, absent from this base: refusals that name rows and disable Import, Jest and Selenium results, and its merge-forward ports."
    load_when: Choosing how to show the refusal, writing tests and before the git merge-tree check.
  - path: vault/repositories/galaxy/branches/active/rule_builder_empty_identifiers_25_1/initial_implementation_debrief.md
    why: "Its Jest file mounting the builder on 25.1, `RuleCollectionBuilderIdentifiers.test.js`, is on that branch only, and why it is a separate file."
    load_when: Writing a component test.
  - path: vault/research/Component - Collections - Paired or Unpaired.md
    why: "Which element names a `paired_or_unpaired` collection has, how it nests, and how the server picks elements by name."
    load_when: Deciding what to refuse and what a correct request looks like.
  - path: vault/research/Component - History Panel Selection and Collection Builders.md
    why: "How a history selection reaches the rule builder in the list wizard, and the Selenium helpers. Describes dev: on 25.1 the wizard has no history of its own, uses the current one and renders nothing until it is known."
    load_when: Testing with history datasets, in Jest or E2E.
  - path: vault/repositories/galaxy/branches/active/issue_24532_user_deletion_refusal_25.1/implementation_debrief.md
    why: "Client setup and Jest on release_25.1: yarn, not pnpm; the vue-demi failure after --ignore-scripts; galaxy-bootstrap picks the wrong versions."
    load_when: Running client tests, or if every Jest test fails with hasInjectionContext.
  - path: vault/repositories/galaxy/branches/merged/issue_24469_collection_build_reset_selection_25.1/implementation_debrief.md
    why: "release_25.1 has no Playwright backend; its E2E tests were run with Selenium and Chrome."
    load_when: Writing or running the E2E test.
  - path: vault/repositories/galaxy/branches/merged/selenium_apply_rules_nest_menus/implementation_debrief.md
    why: "Driving the rule builder's mappings from E2E tests; built on 26.2, and its assert_rule_builder_source helper isn't on 25.1."
    load_when: Writing the E2E test.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: "Test classes, smart components and waits. Written for newer code: check helper names against 25.1."
    load_when: Writing or reviewing the E2E test.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: "Import is a GButton, disabled only by aria-disabled, so Selenium's is_enabled() sees it as enabled; written against newer code."
    load_when: Only if the refusal disables Import.
research_requests:
  - vault/agents/gx_research/todo/rule_builder_apply_rules.md
```
