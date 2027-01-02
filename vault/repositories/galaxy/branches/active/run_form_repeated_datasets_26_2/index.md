---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues_incubator/run_form_same_dataset_several_inputs
  - galaxy/issues_incubator/run_form_chosen_dataset_replaced
  - galaxy/branches/run_form_keeps_chosen_dataset_26_1
---
# The run form leaves workflow inputs empty that would start on the same dataset

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:run_form_repeated_datasets_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/run_form_repeated_datasets_26_2)
- [Prepared issue](../../../issues_incubator/incubating/run_form_same_dataset_several_inputs/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `584ffb44874`, 5 commits, pushed.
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

- [Original scope](alts/original_scope.md): no note, and a dataset that needs a conversion counts like a direct match.

## Base

`release_26.2` at `6452a70cad8`, where #25255 did the same for text parameters. The bug is in 25.1 too.
