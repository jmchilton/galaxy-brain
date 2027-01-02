---
upstream_base_branch: release_26.1
related_records:
  - galaxy/issues_incubator/run_form_chosen_dataset_replaced
  - galaxy/branches/run_form_repeated_datasets_26_2
  - galaxy/branches/fetch_import_failures_26_2
  - galaxy/branches/issue_24219_pin_offpage_collections_26.1
---
# The workflow run form keeps the chosen dataset when the history changes

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:run_form_keeps_chosen_dataset_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/run_form_keeps_chosen_dataset_26_1)
- [Prepared issue](../../../issues_incubator/incubating/run_form_chosen_dataset_replaced/index.md) (not filed)

## Status

- **Branch:** implemented and hardened, head `cdc87e982c7`, 6 commits, pushed. Not polished.
- **PR:** none; the issue isn't filed.
- **CI:** Client tests, client linting and Python linting pass on the fork. The rest, including both browser suites, was still queued or running on 2027-01-02.

## Read first

- [Implementation debrief](implementation_debrief.md): what it does, questions for John, limits, how to merge
- [Scope evaluation](scope_evaluation.md), the third
- [Screenshots](screenshot_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): without the form switch and the search
- [Values requests only](alts/values_requests_only.md): without landing requests in the API's format

## Base

`release_26.1` at `95e65deeee1`, the oldest release with the bug (#22643).
