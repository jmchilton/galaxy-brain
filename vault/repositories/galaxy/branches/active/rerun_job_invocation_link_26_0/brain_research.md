```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/rerun_job_not_linked_to_invocation_step/debrief.md
    why: Every reader of the stale link and how it was checked, the tried-out prototype, its subworkflow gap, and the four choices left to the implementer.
  - path: vault/research/Component - Workflow Invocation Models.md
    why: "The tables the rerun must update: step and invocation output associations (datasets and collections), job_id against implicit_collection_jobs_id, and how a subworkflow step's outputs are the child run's objects. Written against dev, so line numbers differ on release_26.0."
    load_when: Implementing or reviewing the link update, especially for enclosing runs of subworkflows.
  - path: vault/repositories/galaxy/issues_incubator/incubating/rerun_job_not_linked_to_invocation_step/proposal.md
    why: Failing API test, reproduction workflow, and the promised behavior and side effects (cancel, object store, job filter, intermediate deletion).
    load_when: Writing the tests and checking scope.
  - path: vault/research/Component - Post Job Actions.md
    why: The remap reapplies immediate actions such as rename, and DeleteIntermediates finds the run through job.workflow_invocation_step, which moving the link takes from the old job and gives to the rerun.
    load_when: Reviewing side effects of moving the link.
  - path: vault/research/Component - Job Completion Lifecycle.md
    why: A finishing job bumps the update_time of invocation steps matched by job_id, which the scheduler watches, so after the move the rerun does the bumping.
    load_when: Testing a run that is still being scheduled.
  - path: vault/projects/workflow_semantics/workflow_semantics_facts.yml
    why: The FAILURE RECOVERY entry and the later rerun_remap_job_id entries state the resume behavior to keep (same invocation, recursive resume) and name the existing test.
  - path: vault/repositories/galaxy/branches/active/invocation_paused_jobs_settled_26_0/implementation_debrief.md
    why: Pending 26.0 client work that makes the open run page follow a rerun; it names this bug as why the page still says "1 failed".
    load_when: Checking the run page in a browser or taking screenshots.
  - path: vault/repositories/galaxy/branches/active/issue_25451_asserted_outputs/initial_implementation_debrief.md
    why: Unmerged dev branch that changes the same remap functions and reads PJAs from the old job's invocation step on rerun, which is gone once the link has moved.
    load_when: Merging forward, or asking what a second remap of the same old job should see.
research_requests:
  - vault/agents/gx_research/todo/job_rerun_remapping.md
```
