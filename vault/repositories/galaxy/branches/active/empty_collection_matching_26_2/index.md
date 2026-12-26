---
upstream_base_branch: release_26.2
related_records: galaxy/branches/collection_matching_typing
---
# empty_collection_matching_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:empty_collection_matching_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/empty_collection_matching_26_2)

## Status

Implemented and pushed: `f04ec3b6bfa`, one commit on `release_26.2` `6724495c325`; not hardened or polished. [Debrief](implementation_debrief.md).

No PR.

Fork CI is running.

## The bug

`MatchingCollections` checks `if not self.linked_structure` to see whether a first linked collection was recorded. An empty collection's structure has length 0, so it is falsy, and the next linked input replaces it without a compatibility check. The result depends on which input is empty.

## Decisions

- John (2026-12-26): treat this as a bug fix, on its own branch against `release_26.2`. Extracted from `collection_matching_typing`, which found it.
- `workflow/map_over.py` has the same kind of check on `progress.subworkflow_structure`. It is left alone: changing it makes some empty subworkflow map-overs fail that work today ([results](../collection_matching_typing/polish_debrief.md)).
