# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_sha_checksum_columns/debrief.md
    why: "What was reproduced and how, choices left to the implementer (refusal, sample sheet SHA keys ignored by the server, blank cells), and trial merges with sibling branches."
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_sha_checksum_columns/proposal.md
    why: "The approach to implement: the three hash names and hash_sha512, blank cells, the parser's type_1 column name, the refusal and its message, and the tests."
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_sha_checksum_columns/reproduce_rule_builder.test.js
    why: "Gets the builder's fetch request from its own methods without rendering; written for Vitest on dev, so it needs porting to Jest on 25.1."
    load_when: Writing the rule builder tests.
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_sha_checksum_columns/reproduce_sample_sheet.patch
    why: "The corrected expectations for two checksum columns in a paired sheet; patches SampleSheetGrid.test.ts, which release_25.1 doesn't have."
    load_when: Writing the sample sheet test, and merging forward to 26.2.
  - path: vault/repositories/galaxy/issues_incubator/incubating/rule_builder_sha_checksum_columns/reproduce_server.py
    why: "Shows which hash names the API model refuses and what both workbook parsers return for one and two checksum columns beside two links."
    load_when: Writing or reviewing the refusal test.
  - path: vault/repositories/galaxy/branches/active/collection_bad_checksum_25_1/index.md
    why: "The fix this branch should merge with or after: until then a wrong checksum in a collection becomes an empty green file."
    load_when: Writing the merge order, or asserting what a wrong checksum does.
  - path: vault/repositories/galaxy/branches/active/rule_builder_empty_identifiers_25_1/implementation_debrief.md
    why: "The other 25.1 change to RuleCollectionBuilder.vue: how it was tested in Jest, why it left hash_sha515 and blank checksum cells alone, and its trial merges."
    load_when: Writing client tests and before the git merge-tree check.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/implementation_debrief.md
    why: "Changes both Vue files on 26.2, shows a refused request's reason in place of the TypeError, and records the reverse-file checksum bug as open."
    load_when: Reviewing merge-forward.
  - path: vault/repositories/galaxy/branches/active/issue_24532_user_deletion_refusal_25.1/implementation_debrief.md
    why: "Client setup and Jest on release_25.1: yarn, not pnpm; the vue-demi failure after --ignore-scripts."
    load_when: Running client tests.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/test_challenges_debrief.md
    why: "How SampleSheetGrid component tests were judged, including the workbook hash type_index case; for the grid as on 26.2 and later."
    load_when: Writing or judging the sample sheet test.
  - path: vault/research/Component - Data Fetch.md
    why: "Map of the fetch path and workbook code; lists the hash keys as SHA1 etc. though requests use SHA-1, and says nothing about the hashes list's names or checksum columns."
    load_when: Orienting; trust the code over it.
  - path: vault/research/Component - UI Error Handling.md
    why: "How a backend MessageException such as the new refusal reaches the client."
    load_when: Implementing or reviewing the refusal.
research_requests:
  - vault/agents/gx_research/todo/workbook_import.md
```
