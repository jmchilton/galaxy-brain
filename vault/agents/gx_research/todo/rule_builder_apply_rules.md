# Component - Rule Builder and Apply Rules

Document the client rule builder and the Apply Rules tool: `RuleCollectionBuilder.vue` and `components/RuleBuilder/` (rule editors, column menus, column definitions and mappings, the JSON source view), each place that opens it (the tool form's `FormRulesEdit.vue`, upload, building collections from a history selection, data libraries), the rule DSL and its two implementations (client `rule-definitions.js`, `lib/galaxy/util/rules_dsl.py`) with their specs, how `__APPLY_RULES__` turns a rule set into a new collection (identifier mappings, nesting and flattening), and how E2E tests drive it (`navigation.yml` `rule_builder`, the `rule_builder_*` helpers, `_tool_open_apply_rules`). Leave out sample sheets and workbook import.

## Why

A branch adding E2E coverage for flattening a `list:list:paired` through the builder's menus found no note on the builder, its DSL or its test helpers. [[Component - Collection API]] and [[Component - Collections - Paired or Unpaired]] only mention it in passing.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_activity_bar_tests/: which menus and mappings produce which collection shape, what of that is already covered by E2E tests, and which helpers drive it
- vault/repositories/galaxy/branches/active/rule_builder_empty_identifiers_25_1/: which checks gate **Import** for each `elementsType` (`validInput`, `validityErrorMessages`), how rows after the rules become element identifiers (`buildRequestElements`), how it differs on `release_25.1`, and how to test it in the client
- vault/repositories/galaxy/branches/active/optional_pair_lone_files_25_1/: how the `paired_or_unpaired_identifier` mapping names elements for links and for history or library datasets, how the builder reports a refusal in modal and in wizard mode, and how the history selection reaches it
