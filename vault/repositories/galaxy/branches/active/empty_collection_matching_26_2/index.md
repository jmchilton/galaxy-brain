---
upstream_base_branch: release_26.2
related_records: galaxy/branches/collection_matching_typing
---
# empty_collection_matching_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:empty_collection_matching_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/empty_collection_matching_26_2)

## Status

Implemented and pushed: `f04ec3b6bfa`, one commit on `release_26.2` `6724495c325`; don't open a PR until the open question is answered. [Debrief](implementation_debrief.md).

No PR.

Fork CI on `f04ec3b6bfa` is green except `test_multi_server_realtime_tool` (an interactive tool job killed with exit code -9, looks unrelated) and macOS startup, which never got a runner.

## The bug

`MatchingCollections` checks `if not self.linked_structure` to see whether a first linked collection was recorded. An empty collection's structure has length 0, so it is falsy, and the next linked input replaces it without a compatibility check. The result depends on which input is empty.

## Open question

The fix breaks an empty map-over that works on `release_26.2`: a subworkflow takes a `paired` and is mapped over a `list:paired`, and a nested subworkflow uses each pair both mapped and whole. With an empty outer list the invocation completes without the fix and fails with it ("Cannot match collection types."); non-empty lists complete either way. Confirmed on this branch and its base (2026-12-27) with [the probe](../collection_matching_typing/probes/test_probe_nested_mixed.py). The planner is at fault: it plans the whole-pair input as mapped when the outer list is empty.

What should happen when two linked collections are both empty but have different types?

1. Allow it: compare only when either has elements. Reverses that part of John's 2026-12-26 ruling until the planner is fixed.
2. Refuse it, after fixing the planner. Not tried.
3. Refuse it, and accept that failure.

## Decisions

- John (2026-12-27): allowing it "seems like the wrong choice", and the branch is on hold for now, without a decision on timing. It already refuses such links. Leave it and `collection_matching_typing`'s copy as they are.
- John (2026-12-26): treat this as a bug fix, on its own branch against `release_26.2`. Extracted from `collection_matching_typing`, which found it.
- `workflow/map_over.py` has the same kind of check on `progress.subworkflow_structure`. It is left alone: changing it makes some empty subworkflow map-overs fail that work today ([results](../collection_matching_typing/polish_debrief.md)).
