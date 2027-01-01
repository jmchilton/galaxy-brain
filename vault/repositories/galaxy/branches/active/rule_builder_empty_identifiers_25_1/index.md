---
upstream_base_branch: release_25.1
related_records:
  - galaxy/issues_incubator/empty_list_identifier_becomes_none
  - galaxy/issues_incubator/optional_pair_lone_file_dropped
  - galaxy/branches/optional_pair_lone_files_25_1
---
# The rule builder refuses rows without a list identifier

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:rule_builder_empty_identifiers_25_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/rule_builder_empty_identifiers_25_1)
- [Prepared issue](../../../issues_incubator/incubating/empty_list_identifier_becomes_none/index.md) (not filed)

## Status

- **Branch:** BLOCKED on a scope decision, head `9b8757e0440`, 8 commits, pushed. Hardened three times, with two expansions. The third scope evaluation wants one more small repair. See the [implementation debrief](implementation_debrief.md).
- **PR:** none; the issue isn't filed.
- **CI:** pending on the fork, no failures yet.

## Alternatives

- [Original scope](alts/original_scope.md): only identifiers are checked.
- [First expansion](alts/expansion_1.md): rules that can't be applied aren't reported.

## Base

`release_25.1` at `a8120bf2f91`: the oldest supported release with the bug, and the fix is a small one in the client. The rule builder's code concerned is the same in 25.1 to `dev`.

`fetch_import_failures_26_2` changes `RuleCollectionBuilder.vue` too. This branch doesn't depend on it.
