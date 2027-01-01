# Scope evaluation

**Recommendation: a modest expansion, in one file.** Make the **Debug** tab name the subworkflow steps whose jobs failed. After this branch, the run in the issue's own screenshot would say "2 failed, 24 of 24 jobs finished.", but its Debug tab lists no failed step, because it skips subworkflows. In `WorkflowInvocationFeedback.vue`, `stepsWithErrors` should also include a subworkflow step if `errorCount` of its own invocation's jobs summary is above 0. In the same file, change "at least one failed job" to "at least one failed or deleted job", since the list includes both. Add a unit test for the component and an E2E test with a failing job in a subworkflow.

Run via Opus 5.6 at low effort.

This comes from reading the code; I haven't run it. `dev` has the same gap.

<details><summary>How to build it</summary>

- **Why it's missed:** the tab matches each step by `job_id` or `implicit_collection_jobs_id`. A subworkflow step has neither, only `subworkflow_invocation_id`. `step_jobs_summary` does return the jobs inside subworkflows, but doesn't say which step they belong to.
- **Data:** no API change. For each step with a `subworkflow_invocation_id`, call `invocationStore.fetchInvocationJobsSummaryForId`, then read it with `getInvocationJobsSummaryById`. That summary includes deeper subworkflows. Fetch explicitly when the tab opens: the getter alone can return a summary cached while the subworkflow was still running.
- **Display:** nothing new. The listed step already expands to `SubworkflowAlert`, which links to the subworkflow's own page, where the bar and Debug tab name the failure.
- **Placement:** put the subworkflow check after the `if (invocationStepSummary)` block, inside the `isWorkflowInput` check. A trial merge of an edit there was clean for this file on 26.1, 26.2 and `dev`.
- **Tests:** the unit test needs a failed subworkflow step (listed), a successful one (not listed), and a stale cached summary (fetched again). For E2E, nest a failing tool as in `WORKFLOW_NESTED_SIMPLE`, but don't let later steps use its output: paused jobs would hide the Debug tab, which is tracked separately.

</details>

## Possible Decompositions

The branch adds 95 lines, just under the 100-line threshold, but the expansion would pass it:

1. **Progress text:** the branch as it is now (move, baseline tests, wording).
2. **Debug tab:** the subworkflow steps, the "failed or deleted" wording and their tests. It doesn't depend on 1, so either can land first.

## Scopes considered

### As implemented

The jobs bar names failed and deleted jobs. Nothing else on the page changes.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue as written</li><li>Finished and tested</li></ul> | <ul><li>For a failure in a subworkflow, the page says jobs failed but not where</li></ul> |

### Debug tab names failed subworkflow steps (recommended)

As described at the top.

| Pros | Cons |
| --- | --- |
| <ul><li>Completes the case in the issue's screenshot</li><li>Client only, one component</li><li>Uses the same words for deleted jobs as the bar</li></ul> | <ul><li>One more request per subworkflow step when the tab opens</li><li>Needs a new E2E workflow</li></ul> |

### Color subworkflows by their jobs in the graph (#23226)

Give subworkflow steps an error, running or ok state in the graph and the Steps tab.

| Pros | Cons |
| --- | --- |
| <ul><li>Shows the failure without opening Debug</li><li>Requested by users</li></ul> | <ul><li>A feature request for all states, assigned to ahmedhamidawan</li><li>Every subworkflow's summary has to be polled during the run</li><li>`useInvocationGraph.ts` differs a lot in 26.2 and `dev`</li></ul> |

### Show the progress text for each subworkflow

Put `jobsProgressText` in `SubworkflowAlert`, so that an expanded subworkflow step reads "1 failed, 2 of 2 jobs finished."

| Pros | Cons |
| --- | --- |
| <ul><li>Reuses the new function</li></ul> | <ul><li>Needs polling during a run</li><li>The user still has to open each subworkflow to find the failed one, unless Debug lists it</li></ul> |

### Give deleted jobs their own part of the bar

Raised in the code quality review: the red part covers failed and deleted jobs together.

| Pros | Cons |
| --- | --- |
| <ul><li>Colors would match the text</li></ul> | <ul><li>Changes `ProgressBar`, which library folders also use</li><li>The text already tells them apart, and the graph also shows deleted jobs in red</li></ul> |

### Tooltip for text that doesn't fit the bar

Show the full text on hover.

| Pros | Cons |
| --- | --- |
| <ul><li>A narrow bar cuts off the text</li></ul> | <ul><li>26.1 and later already have it</li><li>The failure comes first, so it's the last part to be cut off</li></ul> |

### Correct the shared job state lists

Raised in the normal and Codex reviews: on 26.0, `failed` isn't an error state, and `deleting` and `stopping` count as finished.

| Pros | Cons |
| --- | --- |
| <ul><li>Counts would be right in rare states</li></ul> | <ul><li>Already changed in later releases</li><li>Other pages use the lists</li><li>No route from an invocation to `failed` was found</li></ul> |

### Narrower: don't tell deleted jobs from failed ones

Use `errorCount` for the text, as the invocation list on `dev` does.

| Pros | Cons |
| --- | --- |
| <ul><li>Less code</li></ul> | <ul><li>Cancelling a run would report its jobs as failed</li></ul> |

Paused jobs being treated as running is tracked separately and isn't counted here.
