---
related_records:
  - galaxy/issues_incubator/subworkflow_without_outputs_ignores_when
---
# Subworkflow keeps starting jobs after its workflow has failed

A failed invocation's subworkflow stays active and is scheduled on its own. **Recommendation:** don't post. mvdbeek's [#25608](https://github.com/galaxyproject/galaxy/pull/25608) fixes this and has a test for it; it merged into `release_26.0` on 2026-12-30 and still has to be merged forward to 26.1, 26.2 and `dev`. The reproduction hasn't been rerun with it.
