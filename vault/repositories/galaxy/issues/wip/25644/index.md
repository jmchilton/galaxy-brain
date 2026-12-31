---
related_records:
  - galaxy/branches/conditional_subworkflow_nested_list_26_2
  - galaxy/issues_incubator/mapped_subworkflow_longer_inner_list_fails
  - galaxy/issues_incubator/skipped_nested_subworkflow_skips_later_steps
---
# galaxy#25644 — Conditional subworkflow mapped over a nested list runs for the wrong datasets

[Issue](https://github.com/galaxyproject/galaxy/issues/25644)

With a `when` condition and a `list:list`, some datasets are run or skipped against their own condition, without an error.

Fix: [`conditional_subworkflow_nested_list_26_2`](../../../branches/active/conditional_subworkflow_nested_list_26_2/index.md).
