# Debrief

Recommendation: post.

## Reproduced

Run on `release_26.2` at 6724495c325 with the exact workflow in the proposal, through the framework test harness. The branch's own test workflow for this case also fails on that code. Later releases and `dev` were only read, not run.

The proposal's table is the full result. In the failing run, the three copy jobs still run afterwards: see [`failed_workflow_keeps_running_subworkflow`](../failed_workflow_keeps_running_subworkflow/index.md).

## Why three issues

A user would see three different things: wrong datasets run ([`conditional_subworkflow_nested_list_wrong_datasets`](../conditional_subworkflow_nested_list_wrong_datasets/index.md)), a failed invocation without any condition ([`mapped_subworkflow_longer_inner_list_fails`](../mapped_subworkflow_longer_inner_list_fails/index.md)), and unrelated steps skipped ([`skipped_nested_subworkflow_skips_later_steps`](../skipped_nested_subworkflow_skips_later_steps/index.md)). Each can be fixed and checked alone. The first two share a lookup in `structure.py`, but correcting the position for nested lists would leave the `IndexError`, and avoiding the `IndexError` would leave the wrong datasets.

The drafts don't mention each other because they have no issue numbers yet. Once posted, link the first two in their Context sections.

## Prior threads

- #23369 (closed) described this failure and had a test workflow for it, among other things. Its reviewer asked what bug it fixed. This draft starts from four runs of one workflow, and links that PR.
- #23426 and #23676 are about the number of runs and the shape of the output. The draft takes no position.

## Review

One round. It corrected the version claim from 23.0 to 23.1: before #16641, a subworkflow without a condition kept no `when` values. I checked this in the 23.0 and 23.1 code. It also added #23369, said that all four runs should complete, and explained the unused `sample` input before the table.
