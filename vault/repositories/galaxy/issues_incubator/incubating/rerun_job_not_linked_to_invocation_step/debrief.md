# Debrief

**Recommendation: post.** It's real, in every release, and worse than first seen: the workflow run keeps the failed output too, not only the old job, and later steps can get stuck on it.

## Is keeping the old job intended?

**I found nothing that says so, and the code for mapped-over steps does the opposite.**

- **Mapped-over step:** the rerun takes the failed job's place in the step. That's deliberate: it came with 🔀 #5247 (18.01), and an API test expects the step's job to be `ok` afterwards.
- **Plain step:** the same function resumes the waiting jobs and applies the step's rename to the new output, but never touches the step. No comment, issue or PR gives a reason. #5247 was about replacing failed elements of collections, so plain steps were probably just not thought of.
- **History of the run:** a mapped-over step loses its link to the failed job. Galaxy doesn't record which job was a rerun of which.

## Checked

Exploratory API tests on `dev` (f7bed96c7b2) and `release_26.0`, with the same results. They used a plain and a mapped-over step, a step scheduled after the rerun, and a second rerun after a failed one.

| What reads the link | Plain step after a good rerun | How checked |
| --- | --- | --- |
| Run page: jobs bar, **Steps**, graph, **Debug** | the failed job | API; screenshot of a 26.0 branch |
| Invocation API: step's job and outputs, run's outputs, job states, runs filtered by job | the failed job and dataset | run |
| **Metrics** | the failed job | run |
| BioCompute Object | the failed dataset | run |
| RO-Crate | the output is missing | run; see below |
| Report | the failed dataset or job | code: it resolves names through the run's outputs and the step's job |
| Later steps of a run still being scheduled | get the failed dataset, stay paused | run |
| Second rerun | loses the step's rename | run |
| Object store chosen for the run | not used for the rerun | code |
| Cancelling the run | doesn't stop the rerun | code |
| Deleting intermediate datasets (a step's action) | skipped for the rerun | code |
| Extracting a workflow from a history | may miss the connections of the rerun's parameters | code |

**The run's state** doesn't depend on it much: the run is `completed` before and after, because failed and paused jobs count as done. The job counts stored at completion stay as they were, for mapped-over steps too.

**Without the "Resume dependencies" option** the rerun is a separate job. Nothing should change there.

**Oldest supported release:** 26.0. 25.1 has the same code, but 25.1.0 is more than a year old (2025-12-12). The code for plain steps has been like this at least since 18.01.

## The fix, tried out

A throwaway prototype of about five lines in `_remap_job_on_rerun` links the step, its outputs and the run's outputs to the rerun. With it, every line marked "run" above is right, except the RO-Crate. The existing tests for resuming workflows pass.

The API test in the proposal fails on `dev` at its first `assert`, and passes with the prototype.

<details><summary>The prototype, in front of the loop over <code>old_job.output_datasets</code></summary>

```python
if wf_step := old_job.workflow_invocation_step:
    wf_step.job = current_job
    for output_assoc in [*wf_step.output_datasets, *wf_step.workflow_invocation.output_datasets]:
        if output_assoc.dataset in remapped_hdas:
            output_assoc.dataset = remapped_hdas[output_assoc.dataset]
```

</details>

**It misses subworkflows:** the outer run keeps its own record of a subworkflow's outputs, and that still names the failed dataset. This comes from the code, and isn't tested.

## Not covered by other work

- **🎯 #19918** is the closest: the rerun's output is hidden in the history. Same function, other problem. It also explains the RO-Crate, which leaves out hidden datasets. So today the good output is in neither the history nor the run. Fixing both together makes sense.
- **`invocation_failed_jobs_text_26_0` and `invocation_paused_jobs_settled_26_0`** change only the client, and don't fix this.
- **🎯 #24174 / 🔀 #24786** record which *run* a rerun of a whole workflow came from.
- **🎯 #18442** asks to rerun all failed jobs of a step at once.

## For the implementer to decide

1. **Move the link (proposed), or keep the failed job and link the two jobs.** Moving is small and matches mapped-over steps, but the run then no longer shows that a job failed first, or that the user changed settings for the rerun.
2. **The last step of a workflow.** The form offers the option only if other jobs wait for the output or the job made a collection. A failed last step that makes only datasets can't be replaced there, so the fix alone doesn't help. Offering it needs another label than "Resume dependencies from this job?".
3. **When to switch:** on submitting the rerun, as mapped-over steps do (proposed), or only once it succeeds.
4. **Base branch:** the code is the same in 26.0 to `dev`, so it can start at `release_26.0`.

## Before filing

The screenshot is linked from `main` of galaxy-brain, in this directory. It shows up only once it's pushed, and filing moves the directory. Upload it to GitHub, or pin the link to a commit.

## Review

One round, by a fresh subagent, from the code and the logs of the test runs. It corrected the PR that made mapped-over steps follow a rerun, narrowed two claims (the second rerun and the last step), and found the gap with subworkflows. It also noted that the issue's API test hadn't run yet. The test turned out to have a wrong input lookup, which is fixed.

## Seen on the way

A mapped-over step has a smaller gap of its own: the step's rename isn't applied to a rerun, because that code only looks at the direct link. In the test, the new element had the tool's default name. Not in the proposal.
