---
related_records:
  - galaxy/issues_incubator/conditional_subworkflow_nested_list_wrong_datasets
  - galaxy/issues_incubator/mapped_subworkflow_longer_inner_list_fails
---
# Skipping a nested subworkflow also skips unrelated steps after it

In a mapped subworkflow, a nested subworkflow skipped by its `when` also makes later, unrelated steps skip. **Recommendation:** post.
