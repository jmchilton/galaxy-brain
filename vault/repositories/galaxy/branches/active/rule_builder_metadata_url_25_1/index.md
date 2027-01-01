---
upstream_base_branch: release_25.1
related_records: galaxy/issues_incubator/rule_builder_remote_url_column_fails
---
# The rule builder's menus work for remote files

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:rule_builder_metadata_url_25_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/rule_builder_metadata_url_25_1)
- [Prepared issue](../../../issues_incubator/incubating/rule_builder_remote_url_column_fails/index.md) (too small for an issue of its own)

## Status

- **Branch:** polished and ready for final review, head `2828ff13050`, 3 commits, pushed.
- **PR:** none.
- **CI:** mostly still queued on the fork; nothing has failed so far.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md)
- [Implementation debrief](implementation_debrief.md)

## Questions for John

1. Offer only "URL" in "Add Column from Metadata", and drop "URL (deferred)"?
2. Keep the commit that offers the column definitions for remote files (`2828ff13050`)?

The [debrief](implementation_debrief.md#questions-for-john) recommends yes for both.

## Alternative

- [Original scope](alts/original_scope.md): only the metadata menu.

## Base

`release_25.1` at `41ee2dc2dd0`: the oldest release with the problem. Its 12 months of security support ended in December 2026, but it still merges PRs (five on 2026-12-30, one on 2027-01-01).
