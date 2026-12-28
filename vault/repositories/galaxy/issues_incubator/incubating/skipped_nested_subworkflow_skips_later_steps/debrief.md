# Debrief

Recommendation: post.

## Reproduced

Run on `release_26.2` at 6724495c325 with the exact workflow in the proposal, through the framework test harness. The branch's own test workflow for this case also fails on that code. Later releases and `dev` were only read, not run.

| Variant, with `copy_the_notes: false` | Jobs of `second_copy` |
| --- | --- |
| as in the proposal | skipped, skipped |
| condition on a tool step instead of a nested subworkflow | ok, ok |
| `optional_notes` copies the sample | ok, ok |
| `per_sample` gets one dataset | ok |
| `copy_the_notes: true` | ok, ok |

## Why three issues

A user would see three different things: wrong datasets run ([`conditional_subworkflow_nested_list_wrong_datasets`](../conditional_subworkflow_nested_list_wrong_datasets/index.md)), a failed invocation without any condition ([`mapped_subworkflow_longer_inner_list_fails`](../mapped_subworkflow_longer_inner_list_fails/index.md)), and unrelated steps skipped ([`skipped_nested_subworkflow_skips_later_steps`](../skipped_nested_subworkflow_skips_later_steps/index.md)). Each can be fixed and checked alone. The first two share a lookup in `structure.py`, but correcting the position for nested lists would leave the `IndexError`, and avoiding the `IndexError` would leave the wrong datasets.

The drafts don't mention each other because they have no issue numbers yet. Once posted, link the first two in their Context sections.

## Review

One round. It rewrote the introduction so the steps are named in the order they are scheduled. No claims changed.

No existing issue reports this.
