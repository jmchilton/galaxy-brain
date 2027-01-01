# Implementation debrief

**STATUS: BLOCKED, on one small decision.** The branch is finished, reviewed and tested at `57cdf26f113`. But the third scope evaluation still asks for a change, and only two expansions were allowed.

## The decision

**Fix the page's second polling loop here too?** I'd say yes.

- The branch stops one polling loop when the page is closed. The loop above it, which asks whether the run is still being scheduled, has the same leak.
- If the page is closed during a request while the run is still being scheduled, one request every 3 seconds goes on until the browser tab is reloaded. Users don't see it, but the server gets the requests.
- It's one condition and one unit test, in the commit that fixes the first loop. `dev` has a fix already; 26.1 and 26.2 don't. Trial merges show no new conflicts.
- The leak is known from reading the code. Nobody reproduced it in Galaxy.
- It's older than this branch and has nothing to do with paused jobs, so leaving it out breaks nothing.

**If yes:** make the change, run the unit tests of `WorkflowInvocationState` and the type check, and polish. The reviews and browser tests still count, because nothing they cover changes. **If no:** polish as it is. Details are in the [scope evaluation](scope_evaluation.md).

## What it does

When a job fails, the jobs that need its output are paused, and the run is over until the user acts. The invocation page treated such a run as still going. Now:

- **The Debug tab** shows, and **Report** and **Export** are enabled.
- **Cancel stays,** because it deletes the paused jobs.
- **The page polls every 10 seconds** instead of every 3.
- **The jobs bar says what's left:** "1 failed, 1 paused, 1 of 2 jobs finished."
- **The open page follows** when the user resumes, reruns or cancels jobs: the **Steps** and **Debug** tabs, opened steps and the diagram.

Two changes affect every run:

- **A step with jobs left to run says "queued".** A mapped step could say "successful" before all its jobs had run.
- **Only opened steps load their details.** With 50 running steps, the **Steps** tab sent 465 requests in 30 seconds while they were collapsed. Now it sends none.

## Scope

Two expansions, as allowed:

1. [The Steps tab and opened steps follow too](implementation_rescope_debrief.md), not only the Debug tab. The version before is [an alt branch](alts/original_scope.md).
2. [The two changes for every run](implementation_rescope_debrief_2.md). The version before is [an alt branch](alts/first_rescope.md).

In the last round, the structural review also removed the diagram's own timer, as 26.2 did. The diagram follows the page's polls instead.

## Questions for John

The prepared issue made these three choices. They're small to change:

1. **Poll every 10 seconds** while only paused jobs are left? It's `PAUSED_JOB_STATES_POLL_INTERVAL` in `WorkflowInvocationState.vue`.
2. **Keep Cancel** for such a run?
3. **Enable Report and Export** for it?

Two smaller ones that I chose:

- **The jobs bar names paused jobs.** Otherwise "1 of 2 jobs finished" never moves, and nothing says why.
- **The Debug tab stays open once it was available,** as long as the run has failed jobs. Otherwise a resume would throw away a report the user is writing.

## Tests

All on the final code at `57cdf26f113`, unless noted:

- **Browser tests:** all 6 in `test_workflow_invocation_details.py` pass, under both Playwright and Selenium. Two of them are new: one cancels a run with a paused job, the other reruns the failed job.
- **Diagram without its timer:** a temporary browser test showed that it follows a cancel. I removed the test, so nothing in the branch checks this in a browser.
- **Unit tests:** all 67 in the affected folders pass, and each commit passes its own.
- **Type check, ESLint, Prettier, `make format` and Ruff** pass.
- **mypy** reports nothing in the branch's files. It has 4 errors in `driver_factory.py`, which the branch doesn't touch. They appear because I installed `pyvirtualdisplay` in the worktree for Selenium.
- **Fork CI** was still running for this head. For the earlier head `1b9342d753a`, all 23 runs that finished were green, both browser suites included. The integration tests were cancelled by the next push, and CWL conformance was skipped.

The hardening steps all ran in each of the three rounds, up to the scope evaluation. The screenshots were [taken and checked](screenshot_debrief.md) once, at the end.

## Known gaps

- **After a failed plain job is rerun successfully, the page still says "1 failed".** The server keeps the step linked to the old job. It has its own row in the findings triage.
- **A report draft is lost** when a rerun removes the run's last failed job.
- **An opened mapped step keeps listing the old job** if its rerun also fails between two polls. Reloading the page fixes it.
- **Findings 17 and 20** (step numbers in a subworkflow's failure message, gray subworkflows in the diagram) have their own work.

## Merging forward

- **Parent first:** the branch needs `invocation_failed_jobs_text_26_0`.
- **26.1:** few conflicts.
- **26.2 and `dev`:** they already have the page-following steps and no timer in the diagram. Keep their `InvocationGraph.vue`, `WorkflowInvocationOverview.vue` and `sharedPromise.ts`.
- **`useInvocationGraph.ts`:** use this branch's `getStepStateFromJobStates`, and delete the one inside `useInvocationGraph`. If both stay, the page uses the old rule while the tests check the new one.
- **`WorkflowInvocationStep.vue`:** use this branch's polling everywhere.
- **`dev`:** the progress logic moved to `useInvocationProgress.ts`, so that part is ported by hand.

The conflict counts are in the [structural review](thermo_nuclear_review.md).

## Snapshot

```
created differential-review/snapshots/20270101T100730Z-hardening-57cdf26f113f.json
  hardening @ 57cdf26f113f vs invocation_failed_jobs_text_26_0 (merge-base ae423c86e614)
  since 20270101T073331Z-implementation-d9fdbdd99e9f:
    commits: 3 same, 1 rebased, 3 changed, 4 new, 2 dropped
    hunks:   45 carried, 7 changed, 18 new, 7 dropped
    changed 9343945186df Make updates of an invocation's steps safe to repeat (2 differing hunks)
    new     2375067ef8fd Work out a step's state from its jobs in a function of its own
    changed 6ecd6c7c9a0b Keep steps on the invocation page current when jobs are resumed or cancelled (4 differing hunks)
    new     c876709307f1 Keep subworkflow steps current in the invocation page's Debug tab
    new     7ffe0f5d2943 Show a step as queued while it still has jobs to run
    changed 37730b64dceb Load the details of an invocation's step only when it's opened (8 differing hunks)
    new     57cdf26f113f Let the invocation graph follow the page instead of its own timer
```
