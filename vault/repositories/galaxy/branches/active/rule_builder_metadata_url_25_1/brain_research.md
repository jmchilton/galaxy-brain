# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_remote_url_column_fails/debrief.md
    why: "What was reproduced, why one menu entry is enough, why the server and rules spec stay unchanged, trial merges with sibling branches, and what is not part of this."
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_remote_url_column_fails/proposal.md
    why: "The approach to implement: one `uri` entry labelled \"URL\", `url_deferred` dropped, and the test."
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_remote_url_column_fails/reproduce_metadata_menu.test.js
    why: "Mounts the builder and drives the real rule editor through every menu entry for every source; Vitest for 26.2 and dev, so it needs porting to Jest on 25.1."
    load_when: Writing the client unit test.
  - path: vault/repositories/galaxy/branches/active/rule_builder_empty_identifiers_25_1/initial_implementation_debrief.md
    why: "Its Jest file mounting the builder on 25.1 is on that branch only (`RuleCollectionBuilder.test.js` starts at 26.0); also why Import can stay enabled after a rule fails."
    load_when: Writing the test, above all one that asserts Import is enabled or disabled.
  - path: vault/repositories/galaxy/branches/active/issue_24532_user_deletion_refusal_25.1/polish_debrief.md
    why: "Client setup for Jest on release_25.1, including the vue-demi failure after `--ignore-scripts`."
    load_when: Running client tests, or if every Jest test fails with hasInjectionContext.
  - path: vault/repositories/galaxy/branches/active/optional_pair_lone_files_25_1/implementation_debrief.md
    why: "Another open 25.1 change to the same component, with its trial merges and what its Jest file needs from 26.0 on."
    load_when: Before the git merge-tree check and when planning the merge forward.
research_requests: []
```
