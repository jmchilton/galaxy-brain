# First scope expansion

The first scope evaluation asked for a small expansion, and it's done: **after the user resumes or cancels paused jobs, the whole open page follows, not only the Debug tab.**

- **Steps tab:** the step headers follow the jobs while the tab is open.
- **Opened steps:** the list of jobs in a mapped step loads again when its jobs change.
- **Mapped steps with some deleted jobs** say "deleted", not "successful". This also shows in the diagram, for every run.
- **Skipped steps** no longer make the Steps tab send a request every 3 seconds for as long as it's open.

The version without this is kept as [an alt branch](alts/original_scope.md). The [first round of debriefs](earlier_drafts/1/scope_evaluation.md) is in `earlier_drafts/1/`.

## How it works

- `useInvocationGraph.ts` watches the invocation and its job states, and updates the steps once the workflow is loaded. 26.2 does the same. The Debug tab's own watcher for this is gone.
- `WorkflowInvocationStep.vue` loads a step again when the job states it shows differ from those the page has. It uses the page's definition of "settled", and also waits for jobs that are being deleted.
- `WorkflowInvocationFeedback.vue` still asks for the jobs of subworkflows itself, now also for those with failed jobs, in case one is rerun.

## Review

A [review subagent](subagents/rescope_review.md) found three problems in the new code. All are fixed, each with a test that fails without the fix.

## Tests

- **Unit tests:** the `WorkflowInvocationState` and `Workflow/Invocation` folders passed (43). One more test, for skipped jobs, was added afterwards and passed with its file.
- **E2E:** all 5 tests in `test_workflow_invocation_details.py` passed under Playwright. The one for paused jobs now also cancels from the Steps tab and waits for "paused" to become "deleted".
- **An earlier E2E run failed** with timeouts while pages loaded, when the machine was overloaded. It passed twice after that.
- **Type check, ESLint and Prettier** passed.

## Merging forward

On 26.2 and `dev`, keep their version of `useInvocationGraph.ts` and add only the "deleted" rule.

## Snapshot

```
created differential-review/snapshots/20270101T041605Z-implementation-aa34a8f9036b.json
  implementation @ aa34a8f9036b vs invocation_failed_jobs_text_26_0 (merge-base ae423c86e614)
  since 20270101T015947Z-implementation-b14427b2f5b5:
    commits: 0 same, 0 rebased, 2 changed, 3 new, 1 dropped
    hunks:   11 carried, 9 changed, 26 new, 6 dropped
    changed 9d2bff107835 Baseline tests for the invocation page with paused jobs (5 differing hunks)
    new     dfbfc73495f9 Stop polling for job states once the invocation page is closed
    changed 5319eeae8958 Treat a run with only paused jobs left as settled on the invocation page (21 differing hunks)
    new     5defef46c49e Keep steps on the invocation page current when jobs are resumed or cancelled
    new     aa34a8f9036b Keep subworkflow steps current in the invocation page's Debug tab
```
