---
upstream_base_branch: release_25.1
related_records:
  - galaxy/issues_incubator/optional_pair_lone_file_dropped
  - galaxy/branches/rule_builder_empty_identifiers_25_1
---
# The rule builder keeps files without a partner

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:optional_pair_lone_files_25_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/optional_pair_lone_files_25_1)
- [Prepared issue](../../../issues_incubator/incubating/optional_pair_lone_file_dropped/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `cc7814b252d`, 9 commits, pushed.
- **PR:** none; the issue isn't filed.
- **CI:** two workflows pass on the fork, none has failed, 22 are still queued.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), with the questions for John
- [Implementation debrief](implementation_debrief.md)

## Base

`release_25.1` at `41ee2dc2dd0`, the oldest release with the problem. It still merges ordinary fixes: #25506 on 2027-01-01, #25605 and #25621 on 2026-12-30.
