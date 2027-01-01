# Review of the Debug tab change

Run on `b7c0d2d77ca`. Nothing blocking. Acted on the weak check in the Selenium test: the working subworkflow now comes first, so its summary is requested before the failing one's.

Not acted on:

- **The bar can be stale while the tab isn't.** If a failed job in a subworkflow is rerun with remapping and the user comes back without a reload, the bar still says "1 failed" and the tab lists nothing. The stale bar predates the branch.
- **The Steps tab and the graph still show a failed subworkflow as "queued".** That's in `useInvocationGraph` and belongs to #23226. `failedSubworkflowStep.ts` can go once that's done.

<details><summary>Checked, no problem found</summary>

- `jobs_summary` recurses through nested subworkflows (`managers/jobs.py:1589-1608`). A mapped-over subworkflow step has one invocation, whose summary counts all its jobs.
- A subworkflow step has no job ID, so it can't match another step's summary. Steps are looked up by position, as before.
- The tab only mounts once scheduling and jobs are finished, so it sees the final steps.
- After a failed request the step is missing, as before the change, or an older summary is used. Reopening the tab tries again.
- The merged component on 26.2 reads consistently.

</details>
