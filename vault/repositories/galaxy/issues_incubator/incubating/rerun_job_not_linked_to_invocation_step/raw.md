# A rerun job doesn't replace the failed job in the workflow run

Found while building [`invocation_paused_jobs_settled_26_0`](../../../branches/active/invocation_paused_jobs_settled_26_0/index.md), not in the field guides:

A plain (not mapped over) step of a workflow run has a failed job. The user reruns it with "Resume dependencies from this job?" and the rerun succeeds. The page of the run still says "1 failed" and the step still says "failed", also after a reload, because the server keeps the step linked to the old job.

Where it was noted in that branch's records:

- [Initial implementation debrief](../../../branches/active/invocation_paused_jobs_settled_26_0/initial_implementation_debrief.md), "Found on the way"
- [Implementation debrief](../../../branches/active/invocation_paused_jobs_settled_26_0/implementation_debrief.md), "Known gaps"
- [Scope evaluation](../../../branches/active/invocation_paused_jobs_settled_26_0/scope_evaluation.md), "Link the step to the rerun job"
- [Screenshot debrief](../../../branches/active/invocation_paused_jobs_settled_26_0/screenshot_debrief.md), `invocation_steps_resumed_job.png` ([copy](invocation_steps_resumed_job.png))

To settle: is keeping the old job intended, what else reads the link, what would change if it moved, and which releases have it?
