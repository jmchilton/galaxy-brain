---
upstream_base_branch: release_26.2
related_records: galaxy/branches/mapping_axes_model
---
# unlinked_map_over_identifiers_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:unlinked_map_over_identifiers_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/unlinked_map_over_identifiers_26_2)

## Status

Implemented and pushed: `f360a62d956`, one commit on `release_26.2` `6724495c325`; not hardened or polished. [Debrief](implementation_debrief.md).

No PR.

Fork CI is green except macOS startup and the tool framework tests, which got 503s from outside servers and are being rerun.

## Open question

What should Galaxy do when a collection is mapped against an unlinked batch of individually selected datasets? A list of 3 and 2 datasets are 6 jobs; Galaxy runs 3 and reports nothing, here and on the base. The output collection only has a level for the list. Recommended: refuse the request with a message, since the output has no place for the other jobs. Not part of this branch.

## Decisions

- John (2026-12-27): fix this on `release_26.2`, on its own.
- The jobs change order, not the output: the type, nesting and identifiers of output collections are what users and downstream workflows already have.
