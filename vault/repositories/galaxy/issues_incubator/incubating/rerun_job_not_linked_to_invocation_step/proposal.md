# Workflow run keeps the failed job and its output after a successful rerun

After a failed workflow step is rerun successfully with **Resume dependencies from this job?**, the workflow run still points at the failed job and its failed output.

![Steps tab of a run: step 2 "fails" is red and says failed, step 3 "waits", which used its output, is green. The history has only green datasets.](https://raw.githubusercontent.com/jmchilton/galaxy-brain/main/vault/repositories/galaxy/issues_incubator/incubating/rerun_job_not_linked_to_invocation_step/invocation_steps_resumed_job.png)

Step 2 failed and was rerun. Step 3 was waiting for it and ran fine on the new output, but step 2 stays "failed" for good, also after a reload. (Taken on a 26.0 branch that changes the wording of the jobs bar, but not the states.)

A step that is mapped over a collection (one job per element) does follow the rerun; a plain step (a single job) doesn't. The same rerun in both cases, through the API on `dev` (f7bed96c7b2), with the same result on `release_26.0`:

| After the successful rerun | Mapped-over step | Plain step |
| --- | --- | --- |
| Job of the step | ✅ the rerun | ❌ the failed job |
| Job states of the run | ✅ all 4 jobs `ok` | ❌ 1 `ok`, 1 `error` |
| Output of the step | ✅ has the new dataset | ❌ the failed dataset |
| **Metrics** tab | ✅ the rerun | ❌ the failed job |
| BioCompute Object | ✅ lists the new dataset | ❌ lists the failed dataset |

It isn't only the display:

- **Workflow outputs:** if the step's output is a workflow output, the run's **Outputs** tab and its report use the failed dataset.
- **Steps scheduled later stay stuck:** if the run is still being scheduled, for example at a pause step, later steps that use the output get the failed dataset. Their jobs are paused, although the rerun worked.
- **A second rerun loses the step's rename:** if the first rerun fails too and is itself rerun, the output no longer gets the name set in the workflow.

<details><summary>Steps to reproduce</summary>

With Galaxy's test tools, run this workflow on a text dataset named `fail`:

```yaml
class: GalaxyWorkflow
inputs:
  input1: data
outputs:
  result:
    outputSource: fails/out_file1
steps:
  fails:
    tool_id: fail_identifier
    state: {failbool: true}
    in: {input1: input1}
  waits:
    tool_id: cat
    in: {input1: fails/out_file1}
```

1. Rerun the failed job with "The failure property" off and "Resume dependencies from this job?" on.
2. Wait until the job of `waits` is done.
3. Open the run: `fails` is still "failed", and the output `result` is the failed dataset.

</details>

<details><summary>Failing API test</summary>

On `dev`, with this added to `TestWorkflowsApi` in `lib/galaxy_test/api/test_workflows.py`, the first `assert` fails:

```python
@skip_without_tool("fail_identifier")
@skip_without_tool("cat")
def test_workflow_step_follows_remapped_rerun(self):
    with self.dataset_populator.test_history() as history_id:
        summary = self._run_workflow(
            """
class: GalaxyWorkflow
inputs:
  input1: data
outputs:
  result:
    outputSource: fails/out_file1
steps:
  fails:
    tool_id: fail_identifier
    state:
      failbool: true
    in:
      input1: input1
  waits:
    tool_id: cat
    in:
      input1: fails/out_file1
test_data:
  input1:
    value: 1.fasta
    type: File
    name: fail
""",
            history_id=history_id,
            assert_ok=False,
            wait=True,
        )
        invocation = self.workflow_populator.get_invocation(summary.invocation_id)
        failed_job_id = invocation["steps"][1]["job_id"]
        rerun = self.dataset_populator.run_tool(
            "fail_identifier",
            {
                "input1": {"values": [{"src": "hda", "id": invocation["inputs"]["0"]["id"]}]},
                "failbool": "false",
                "rerun_remap_job_id": failed_job_id,
            },
            history_id,
        )
        self.dataset_populator.wait_for_job(invocation["steps"][2]["job_id"])
        invocation = self.workflow_populator.get_invocation(summary.invocation_id)
        assert invocation["steps"][1]["job_id"] == rerun["jobs"][0]["id"]
        assert invocation["outputs"]["result"]["id"] == rerun["outputs"][0]["id"]
        jobs_summary = self._get(f"invocations/{summary.invocation_id}/jobs_summary").json()
        assert jobs_summary["states"] == {"ok": 2}
```

</details>

<details><summary>Cause</summary>

`_remap_job_on_rerun` in `lib/galaxy/tools/actions/__init__.py` puts the rerun in the place of the failed job:

- **Waiting jobs** get the new datasets as input and are resumed.
- **Output collections** get the new datasets in place of the failed ones.
- **A mapped-over step** gets the new job in its `ImplicitCollectionJobs`. `test_workflow_resume_with_mapped_over_collection_input` checks that the step's job is then `ok`.
- **A plain step** keeps its `job_id`, and the step's and the run's output datasets aren't replaced either.

</details>

## Context

Mapped-over steps have followed the rerun since 🔀 #5247 (18.01), which replaced the failed elements of collections and didn't discuss the run's link to plain steps. Related to 🎯 #19918: the same code hides the output of the rerun in the history, so a user sees it neither there (unless they show hidden datasets) nor in the run.

## Proposed Approach

When a failed job of a plain step is rerun with this option, link the step, its outputs and the run's outputs to the rerun, as already happens for mapped-over steps.

<details><summary>Approach details</summary>

- **Where:** `_remap_job_on_rerun`, next to the code that replaces the job of a mapped-over step. It already has the map from old to new datasets.
- **Tried out:** with about five lines there, the test above and the existing tests for resuming workflows pass. The stuck step and the second rerun of a plain step work too.
- **Subworkflows:** the outer run keeps its own record of a subworkflow's outputs, so that has to be updated too. The five lines don't do this yet.
- **The last step of a workflow:** the rerun form offers the option only if other jobs wait for the output, or if the job made a collection (`Job.remappable`). A failed last step that makes only datasets can therefore never be replaced from the form, although it works through the API with the change above. It should be offered there too, with a fitting label.
- **Other effects:** cancelling the run also stops the rerun, the rerun uses the object store chosen for the run, filtering runs by job finds the run by the new job instead of the old one, and steps set to delete intermediate datasets also delete the rerun's.
- **Not covered:** mapped-over steps lose the step's rename on a rerun, for a different reason: their jobs are linked to the step in another way, which the code that applies the rename doesn't look up.
- **Older runs** keep the old link; nothing records which job was a rerun of which.

</details>

## Alternative Approaches

The run could keep the failed job as a record of what happened, and show the rerun beside it. That keeps more history, but needs a new link between the two jobs, and everything that reads a step's job would have to follow it. With the proposed approach the failed job is no longer shown in the run, as for mapped-over steps today, but its output stays in the history as a hidden dataset.

<details><summary>Alternatives In Detail</summary>

### Alternative: Keep the link, and let the run's job states follow the rerun

<details><summary>Description</summary>

#### Details

Store on a job which job it replaces (a new column), and use the newest job when the states of a run are counted.

#### Why the proposed approach is preferred

It fixes only the counts. Outputs, reports, exports, metrics and steps scheduled later read the link in other places, and each needs the same change. Plain and mapped-over steps would still differ. The new column could be added later to show the failed attempts of a step, for both kinds.

</details>

### Alternative: Replace the job only once the rerun has succeeded

<details><summary>Description</summary>

#### Details

Keep the failed job on the step until the rerun is done.

#### Why the proposed approach is preferred

The page wouldn't show that the step is running again, cancelling the run wouldn't stop the rerun, and mapped-over steps already switch as soon as the rerun is submitted.

</details>

</details>
