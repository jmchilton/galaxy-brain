---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/extraction_unticked_input_takes_name
---
# Fix how workflow extraction numbers inputs and outputs with the same name

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:extraction_unticked_input_names_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/extraction_unticked_input_names_26_2)
- [Prepared issue](../../../issues_incubator/incubating/extraction_unticked_input_takes_name/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `cf10ac23bc3`, 19 commits, pushed.
- **PR:** none; the issue isn't filed.
- **CI:** nothing from this branch has failed on the fork. On the head, client unit tests, client linting and the first startup passed. Playwright, Integration Selenium, Tool Shed tests and macOS startup are still running, as of January 2, 2027, 18:19 UTC.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), which has the questions for John

## Background

- [Implementation debrief](implementation_debrief.md): what it does, and the conflicts with #24225
- [Re-scope debrief](implementation_rescope_debrief.md) and [scope evaluation](scope_evaluation.md)
- [How to squash the commits](baseline_refactor.md)
- Reviews: [Codex](codex_review.md), [strict](thermo_nuclear_review.md), [tests](test_challenges_debrief.md), [browser tests](polish_e2e_tests_debrief.md)
- [Screenshots](screenshot_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): names of inputs only

## Base

`release_26.2` at `11dcd0b704f`. The numbers in input names are new in 26.2, which isn't released yet. Draft PR [#24225](https://github.com/galaxyproject/galaxy/pull/24225) ([`extract_next_followups`](../extract_next_followups/index.md)) changes the same form.
