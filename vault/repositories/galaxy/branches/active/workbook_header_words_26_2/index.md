---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/workbook_headers_matched_loosely
---
# Import sheets only read columns that are named like Galaxy's own

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:workbook_header_words_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_header_words_26_2)
- [Prepared issue](../../../issues_incubator/incubating/workbook_headers_matched_loosely/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `34b6256fbc7`, 10 commits, pushed.
- **PR:** none; the issue isn't filed.
- **CI:** mostly still queued on the fork; nothing has failed so far.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), which has the questions for John
- [Implementation debrief](implementation_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): doesn't say which columns are ignored.
- [First expansion](alts/expansion_1.md): without group and name tags in sample sheets, and without the fix for a second sheet.

## Base

`release_26.2` at `6452a70cad8`. The bug is in 25.1 too, but only 26.2 keeps the cells in place when it ignores a column (#25257).
