---
upstream_base_branch: release_25.1
related_records: galaxy/issues_incubator/rule_builder_sha_checksum_columns
---
# Checksum columns of import sheets are checked, each against its own file

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:import_checksum_columns_25_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1)
- [Prepared issue](../../../issues_incubator/incubating/rule_builder_sha_checksum_columns/index.md) (not filed)

## Status

- **Branch:** READY, head `e74afd2f9d8`, 19 commits, pushed. Hardened three times, with two expansions. See the [implementation debrief](implementation_debrief.md).
- **PR:** none; the issue isn't filed.
- **CI:** pending on the fork.

## Base and order

`release_25.1` at `a8120bf2f91`: the checksum columns are new in 25.1, the branch still takes PRs, and the fixes are small.

**Merge it right after `collection_bad_checksum_25_1`.** Until that fix is there, a file that fails its checksum in a collection becomes an empty, green dataset. With this branch, wrong SHA checksums would end that way too, instead of stopping the import. SHA columns of sample sheets are only checked once both are in. This branch doesn't depend on that one's code.

## Questions for John

1. Keep the commit that refuses one checksum for two links (`8aa31ac96fb`)?
2. Make the commits from 26.2 a PR of their own?

The [debrief](implementation_debrief.md#questions-for-john) recommends yes for both.

## Alternatives

- [Original scope](alts/original_scope.md): only what the issue proposes.
- [First expansion](alts/expansion_1.md): without the delimiter fix and the second tag column.
