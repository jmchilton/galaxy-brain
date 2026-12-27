---
upstream_base_branch: release_26.2
related_records:
  - galaxy/branches/issue_24474_collection_input_type_26.2
  - galaxy/branches/collection_matching_typing
---
# workflow_test_collection_types_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:workflow_test_collection_types_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workflow_test_collection_types_26_2)

## Status

Implemented and pushed: `8e5b8204668`, one tests-only commit on `release_26.2` `6724495c325`; not hardened or polished. [Debrief](implementation_debrief.md).

No PR.

Fork CI on `8e5b8204668` is green, Playwright included; macOS startup was cancelled without getting a runner.

## Decisions

- John (2026-12-26): clean these tests up in a branch ahead of the typing work.
- Tests only. A request-time check of declared workflow collection types, which #24474 dropped because of three of these tests, is a possible follow-up and isn't included.
