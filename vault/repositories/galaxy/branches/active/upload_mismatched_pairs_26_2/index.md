---
upstream_base_branch: release_26.2
blockers: galaxy/branches/upload_list_unique_names_26_1
related_records:
  - galaxy/issues_incubator/upload_pairs_by_order
---
# The upload form doesn't warn when the files of a pair don't match

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:upload_mismatched_pairs_26_2?expand=1) (not yet, see "Parent branch")
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/upload_mismatched_pairs_26_2)
- [Prepared issue](../../../issues_incubator/incubating/upload_pairs_by_order/index.md) (not filed)

## Status

- **Branch:** hardened and ready for polishing, head `47a6568343f`, pushed.
- **PR:** none. It has to wait for the parent branch.
- **CI:** queued on the fork.

## Review

- [Implementation debrief](implementation_debrief.md), which has the questions for John
- [Screenshots](screenshot_debrief.md)

## Parent branch

It builds on [`upload_list_unique_names_26_1`](../upload_list_unique_names_26_1/index.md), which isn't merged and has base 26.1. The merge commit `f17a45612f0` brings it in. The six commits after that are this branch's own work.

Open the PR only once the parent is merged into 26.1 and merged forward to 26.2. Then drop the merge commit first:

```
git rebase --onto upstream/release_26.2 f17a45612f0 upload_mismatched_pairs_26_2
```

Until then, compare with `f17a45612f0`, not with the base.

## Alternative

- [Original scope](alts/original_scope.md): without clean names for pairs and without the warning in the builder for a single pair.
