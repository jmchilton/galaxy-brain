# Second scope expansion

The second scope evaluation asked for two small changes, and both are done. They affect every run, not only those with paused jobs:

- **A step that still has jobs to run says "queued".** Before, a mapped step with some jobs done and others waiting said "successful". A step mapped over an empty collection said "deleted", and now says "successful".
- **The Steps tab loads a step's details only when the step is opened.** Before, it sent one request per step when it opened, and then one every 3 seconds for each unfinished step, even collapsed. The **Debug** tab did the same for the steps it lists. The headers of collapsed steps don't need those requests.

Users will notice one difference: opening a step for the first time briefly shows "Loading invocation step details".

The version without this is kept as [an alt branch](alts/first_rescope.md). The [second round of debriefs](earlier_drafts/2/scope_evaluation.md) is in `earlier_drafts/2/`.

## How it works

- **`useInvocationGraph.ts`:** failed, running and paused jobs still decide a step's state first. Then, if any job is unfinished, the step is "queued", or "running" if a job is stopping early. Only then can it be "deleted".
- **`WorkflowInvocationStep.vue`:** reading a step's details from the store is what requests them, so a collapsed step no longer reads them. Polling stops when the step is closed or removed from the page.
- **Not in the evaluation:** the empty collection. I found it while changing the rule, and it took one condition.

## Review

A [review subagent](subagents/rescope_review_2.md) found two small problems in the new code. Both are fixed, each with a test that fails without the fix.

## Tests

- **Unit tests:** all 67 in the `WorkflowInvocationState` and `Workflow/Invocation` folders and for `useInvocationGraph` passed.
- **E2E:** all 6 tests in `test_workflow_invocation_details.py` passed under Playwright, before the review's fixes. They run again in the next hardening round.
- **Type check, ESLint and Prettier** passed with the final code.

## Merging forward

The second evaluation's trial merges found no new conflicts from either change in 26.1, 26.2 or `dev`. All three have both problems.

## Snapshot

```
created differential-review/snapshots/20270101T073331Z-implementation-d9fdbdd99e9f.json
  implementation @ d9fdbdd99e9f vs invocation_failed_jobs_text_26_0 (merge-base ae423c86e614)
  since 20270101T041605Z-implementation-aa34a8f9036b:
    commits: 0 same, 2 rebased, 2 changed, 5 new, 1 dropped
    hunks:   28 carried, 10 changed, 21 new, 8 dropped
    changed 26947c5cf578 Baseline tests for the invocation page with paused jobs (1 differing hunk)
    new     4e56c6ca1ee8 Match invocation steps to their job summaries in one place
    new     412e0724f15a Make updates of an invocation's steps safe to repeat
    new     dda788434764 Keep steps on the invocation page current when jobs are resumed or cancelled
    changed a30e1e63be24 Keep subworkflow steps current in the invocation page's Debug tab (3 differing hunks)
    new     f23c70a1bcc4 Show a step as queued while it still has jobs to run
    new     d9fdbdd99e9f Load the details of an invocation's step only when it's opened
```
