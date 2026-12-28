---
upstream_base_branch: release_26.2
related_records: galaxy/branches/mapping_axes_model
---
# unlinked_map_over_identifiers_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:unlinked_map_over_identifiers_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/unlinked_map_over_identifiers_26_2)

## Status

Polishing in progress. One commit, `f360a62d956`, on `release_26.2` `6724495c325`; not hardened. [Debrief](implementation_debrief.md).

No PR.

Fork CI is green except macOS startup.

## Open question

What should Galaxy do when a collection is mapped together with a batch of individually selected datasets, and one of the two is unlinked? A list of 3 and 2 datasets are 6 jobs; Galaxy runs 3 and reports nothing, here and on the base. The output collection only has a level for the list. Recommended: refuse the request with a message, since the output has no place for the other jobs. Not part of this branch.

If the datasets are the unlinked ones, the nested request formats (`21.01` and `request`) usually fail on the base. With this branch they run the 3 jobs without a message too, so the refusal is worth landing soon after it.

## Decisions

- John (2026-12-27): fix this on `release_26.2`, on its own.
- The jobs change order, not the output: the type, nesting and identifiers of output collections are what users and downstream workflows already have.
