---
upstream_base_branch: dev
related_records: galaxy/issues_incubator/cut_drops_hash_lines
---
# Cut can keep lines that start with #, and says how many it left out

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:cut_reports_skipped_lines?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/cut_reports_skipped_lines)
- [Prepared issue](../../../issues_incubator/incubating/cut_drops_hash_lines/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `a65a59f3dad`, five commits, pushed.
- **PR:** none; the issue isn't filed.
- **CI:** two reds on the fork, neither from this branch: `test_unparsable_metadata` in Test Galaxy packages, most likely because of a new Pillow, and macOS startup, which never got a runner.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), which has the questions for John

## Background

- [Implementation debrief](implementation_debrief.md): what it does, limits
- [Scope evaluation](scope_evaluation.md), the second, and the [rescope debrief](implementation_rescope_debrief.md)
- [Screenshots](screenshot_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): only the message and the help.

## Base

`dev` at `a6a05e651e6`. It is an improvement with a new setting, not a regression.
