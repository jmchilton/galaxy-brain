---
related_records: galaxy/branches/rerun_job_invocation_link_26_0
---
# Workflow run keeps the failed job and its output after a successful rerun

A plain step stays linked to its failed job and failed output after "Resume dependencies from this job?", while a mapped-over step follows the rerun. Steps scheduled later can get stuck. **Recommendation:** post. See the [debrief](debrief.md).

Implemented in [`rerun_job_invocation_link_26_0`](../../../branches/active/rerun_job_invocation_link_26_0/index.md).
