# Scope evaluation

**Recommendation: as implemented. Add nothing and remove nothing.** The jobs bar says how many jobs failed, and the **Debug** tab names the right steps, including subworkflows and steps after one that never started. That covers the issue, the run in its screenshot, and the related bugs in the code the branch touches. What's left is rare, is an open feature request, or needs a server change.

Run via Opus 5.6 at low effort.

This is the third evaluation. I looked for another modest expansion first, and found none worth its cost. This comes from reading the code and the reviews; I ran only trial merges.

**For the merge forward:** the branch merges cleanly into 26.1, and into 26.2 with the one accepted conflict. On `dev`, five files conflict. There, keep `dev`'s step lookups, and move the new progress text into `useInvocationProgress.ts`. The subworkflow part of the Debug tab is new on `dev` too, so it mustn't get lost in the merge.

## Possible Decompositions

The branch adds 251 lines, 148 of them tests and test workflows. It could split into three PRs:

1. **Progress text:** the move into a function, the baseline tests and the new wording (commits 1 to 3).
2. **Step lookup:** finding steps by `order_index`, and its E2E test (commit 4). The lookups are a backport from `dev`. The test checks the wording from 1.
3. **Debug tab:** subworkflow steps, "failed or deleted", and their E2E test (commit 5). It uses `failedCount` from 1 and the lookup from 2.

The commits are already in this order.

## Scopes considered

### As implemented (recommended)

The bar names failed and deleted jobs, the Debug tab lists subworkflow steps that have them, and the page finds steps by `order_index`.

| Pros | Cons |
| --- | --- |
| <ul><li>The page says that jobs failed, and in which steps</li><li>Reviewed, with an E2E test for each of the three parts</li><li>Only one small conflict up to 26.2</li></ul> | <ul><li>The graph and Steps tab still say "queued" for a failed subworkflow</li><li>One label is still looked up by position</li></ul> |

### Fix the last lookup by position

Change `steps[stepInput.source_step]` in the template of `WorkflowInvocationStep.vue` to a search by `order_index`. Codex raised it this round.

| Pros | Cons |
| --- | --- |
| <ul><li>No lookup by position left on 26.0</li><li>One line, already on `dev`</li></ul> | <ul><li>Only a wrong label on the inputs of a subworkflow that hasn't started</li><li>Conflicts with both 26.1 and 26.2</li></ul> |

### Show failed subworkflows in the graph and Steps tab (#23226)

Give subworkflow steps a state from their jobs in `useInvocationGraph.ts`, instead of "queued". This is the biggest gap left.

| Pros | Cons |
| --- | --- |
| <ul><li>All tabs would agree</li><li>`failedSubworkflowStep.ts` could go</li></ul> | <ul><li>Successful subworkflows say "queued" too, so it needs every state, updated during the run</li><li>An open feature request, assigned to ahmedhamidawan</li><li>`useInvocationGraph.ts` differs a lot in 26.2 and `dev`</li></ul> |

### Count jobs of a mapped step that was cancelled while creating them

`fetch_job_states` in `managers/jobs.py` leaves these out, so the bar can say "0 of 0 jobs". Codex raised it in both of the last rounds.

| Pros | Cons |
| --- | --- |
| <ul><li>The counts would be right after such a cancel</li></ul> | <ul><li>A server change to counts other pages use</li><li>Not reproduced</li><li>About cancelled runs, not failed ones</li></ul> |

### Refresh the bar after a failed job is rerun

After a rerun in a subworkflow, the bar can still say "1 failed" until the page is reloaded.

| Pros | Cons |
| --- | --- |
| <ul><li>The bar and Debug tab would agree</li></ul> | <ul><li>Needs a rule for when a finished run is fetched again</li><li>A reload fixes it</li></ul> |

### Make large workflows cheaper to poll

From the performance review: convert the jobs summary to JSON once per poll in `useInvocationGraph.ts`, not twice per step, and look steps up in a shared map.

| Pros | Cons |
| --- | --- |
| <ul><li>A poll of a 300-step workflow spends about 200 ms in that function</li></ul> | <ul><li>Not about failures, and older than the branch</li><li>The map would differ from `dev` and save at most about 50 ms</li></ul> |

### Narrower: leave out the step lookups

Drop the fourth commit, back to [`alts/first_rescope.md`](alts/first_rescope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>Merges cleanly into 26.2 too</li><li>Five fewer client files</li></ul> | <ul><li>The Debug tab blames the wrong step after one that never started, which the new E2E test reproduced</li></ul> |

### Narrower: only the progress text

The original scope, in [`alts/original_scope.md`](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest fix for the issue as written</li></ul> | <ul><li>For a failure in a subworkflow, the page says jobs failed but not where</li></ul> |

The [first](earlier_drafts/1/scope_evaluation.md) and [second](earlier_drafts/2/scope_evaluation.md) evaluations also ruled out progress text for each subworkflow, a separate bar color for deleted jobs, a tooltip, corrected job state lists, and skipping the Debug tab's requests. Nothing since changes that. Paused jobs are tracked separately and aren't counted here.
