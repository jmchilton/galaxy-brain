---
related_records:
  - galaxy/issues_incubator/mapped_subworkflow_longer_inner_list_fails
  - galaxy/issues_incubator/skipped_nested_subworkflow_skips_later_steps
---
# Conditional subworkflow mapped over a nested list runs for the wrong datasets

With a `when` condition and a `list:list`, some datasets are run or skipped against their own condition, without an error. **Recommendation:** post.
