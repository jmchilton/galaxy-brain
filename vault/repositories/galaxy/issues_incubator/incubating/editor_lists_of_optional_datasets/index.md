---
related_records:
  - galaxy/reviews/25260
  - galaxy/issues_incubator/runtime_dependent_output_filters
---
# Workflow editor can't describe a list with null elements

The editor treats a list whose elements may be null as a list that may be missing, so it won't connect a mapped `when` step to Filter null. [raw](raw.md)
