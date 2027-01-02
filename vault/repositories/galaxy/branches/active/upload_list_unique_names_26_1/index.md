---
upstream_base_branch: release_26.1
related_records:
  - galaxy/issues_incubator/sample_sheet_repeated_identifiers
  - galaxy/issues_incubator/upload_pairs_by_order
blocking: galaxy/branches/upload_mismatched_pairs_26_2
---
# Files with the same name all end up in the list

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:upload_list_unique_names_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/upload_list_unique_names_26_1)
- [Prepared issue](../../../issues_incubator/incubating/sample_sheet_repeated_identifiers/index.md) (not filed). This branch fixes the part about the upload form.

## Status

- **Branch:** polished and ready for final review, head `8daf3d6e5ae`, 8 commits, pushed.
- **PR:** none; the issue isn't filed.
- **CI:** mostly still queued on the fork; nothing has failed so far.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), which has the questions for John
- [Implementation debrief](implementation_debrief.md)

## Alternative

- [Original scope](alts/original_scope.md): the form doesn't show the names of pairs.

## Base

`release_26.1` at `95e65deeee1`: the oldest release with this form, where it is a beta. In 26.2 it is the only upload form. The branch takes PRs.
