---
related_records:
  - galaxy/issues_incubator/job_cache_nested_collection_wrong_elements
---
# Mapping over a nested list with fewer datasets than lists fails

Mapping a tool over `[[a], [], [b]]` or `[[a], []]` fails with a `KeyError`. **Recommendation:** reject as a duplicate of galaxyproject/galaxy#15083, and add the small reproduction there.
