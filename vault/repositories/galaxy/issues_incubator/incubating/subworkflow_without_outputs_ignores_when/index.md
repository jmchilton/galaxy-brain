---
related_records:
  - galaxy/issues_incubator/failed_workflow_keeps_running_subworkflow
---
# Conditional subworkflow without outputs ignores its condition after a delay

In a run that succeeds, steps run for samples whose subworkflow `when` was false. **Recommendation:** don't prepare it. mvdbeek's [#25608](https://github.com/galaxyproject/galaxy/pull/25608), merged into `release_26.0` on 2026-12-30, makes only the parent schedule a subworkflow, which should fix this. The reproduction hasn't been rerun with it.
