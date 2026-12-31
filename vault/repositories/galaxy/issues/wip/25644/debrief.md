# Debrief

Recommendation: post.

## Reproduced

Run on `release_26.2` at 6724495c325 with the exact workflow in the proposal, through the framework test harness. The branch's own test workflow for this case also fails on that code. Later releases and `dev` were only read, not run.

| Variant | Jobs of `copy` for `true, false, false, true` |
| --- | --- |
| subworkflow, `list:list` | ok, ok, skipped, skipped |
| subworkflow, flat `list` | ok, skipped, skipped, ok |
| condition on a tool step, `list:list` | ok, skipped, skipped, ok |

## Why three issues

A user would see three different things: wrong datasets run ([`conditional_subworkflow_nested_list_wrong_datasets`](index.md)), a failed invocation without any condition ([`mapped_subworkflow_longer_inner_list_fails`](../../../issues_incubator/incubating/mapped_subworkflow_longer_inner_list_fails/index.md)), and unrelated steps skipped ([`skipped_nested_subworkflow_skips_later_steps`](../../../issues_incubator/incubating/skipped_nested_subworkflow_skips_later_steps/index.md)). Each can be fixed and checked alone. The first two share a lookup in `structure.py`, but correcting the position for nested lists would leave the `IndexError`, and avoiding the `IndexError` would leave the wrong datasets.

The drafts don't mention each other because they have no issue numbers yet. Once posted, link the first two in their Context sections.

## Review

One round. It made the opener less absolute ("can run"), since the result depends on the values, corrected a claim that nothing shows the skipped dataset, and removed a paragraph that repeated the table.

No existing issue reports this.
