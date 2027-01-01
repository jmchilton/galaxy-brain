# Component - Job Rerun Remapping

Document what happens when a failed job is rerun with `rerun_remap_job_id` ("Resume dependencies from this job?").

Cover:

- **Offering it.** `Job.remappable`, `job_remap` in the tool build response, the checkbox and its label in `ToolForm.vue`, and `rerun_remap_job_id` through `/api/tools` and `/api/jobs` (including the refusal when a rerun would make several jobs).
- **The remap.** `DefaultToolAction._remap_job_on_rerun`, `__remap_data_inputs` and `__remap_parameters` (`tools/actions/__init__.py`): ownership checks, the early commit, the catch-all that logs and carries on, PJA and element-identifier copying, dependent jobs and `Job.resume`, hidden outputs, `replace_failed_elements`, and the swap of the job in `ImplicitCollectionJobs`.
- **What is and isn't rewritten.** A table of every record that points at the old job or its outputs (job associations, HDCAs and elements, invocation step, step and invocation outputs, subworkflow parents, metrics, exports) and whether the remap updates it, for plain and mapped-over jobs.
- **Downstream effects.** Readers of `job.workflow_invocation_step` and `effective_workflow_invocation_step` after a rerun (cancel, object store choice, DeleteIntermediates, update-time bumps, a second rerun), and how an open invocation page notices.
- **Tests.** The resume tests in `lib/galaxy_test/api/test_workflows.py` and the test tools they use.

Check behavior on `dev`; a change that makes the remap also update a plain step's invocation records was in progress on `rerun_job_invocation_link_26_0`. Leave out runner resubmission (requested as `job_resubmission_and_runner_states`), rerunning a whole workflow, and the run form (requested as `workflow_run_form`).

## Why

Linking a workflow run to a rerun needed to know everything the remap rewrites and who reads the old links, and no note covers it: [[Component - Workflow Invocation Models]] says how step links are first written but not that a rerun changes them, and `workflow_semantics_facts.yml` only states that paused steps resume. The same function is behind galaxy#19918 and #18442.

## Requested by

- vault/repositories/galaxy/branches/active/rerun_job_invocation_link_26_0/brain_research.md: needed which links the remap rewrites for plain and mapped-over steps, and what reads them afterwards.
