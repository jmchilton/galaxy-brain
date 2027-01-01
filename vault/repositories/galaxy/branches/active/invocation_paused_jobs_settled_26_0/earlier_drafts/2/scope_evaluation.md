# Scope evaluation, second round

**Recommendation: expand, by two small changes in files the branch already changes.** Keep everything that's there, and add:

1. **A mapped step that still has jobs to run no longer says "successful".** Resuming paused jobs causes this, but so does any run: a mapped step with some jobs "new" and others "queued" says "successful" before any job has started.
2. **The Steps tab loads a step's details only when the step is opened.** Now it sends one request per step when the tab opens. Every unfinished step then asks again every 3 seconds, even collapsed.

It's about 12 lines in two files, without tests. In a trial merge, it adds no conflicts in 26.1, 26.2 or `dev`, which all have both problems.

Run via Opus 5.6 at low effort. This comes from reading the code, the reviews and the three later releases. I made a throwaway sketch of both changes for the trial merges, but ran no tests on it. No code changed.

## Possible Decompositions

The branch at `a30e1e63be2` adds 902 lines, 644 of them tests and a test workflow. It's already split into seven commits. They could become four PRs, in this order:

| PR | Commits | Needs |
| --- | --- | --- |
| **1. Polling stops once the page is closed** | `fee4b13682f` | Nothing |
| **2. Groundwork from 26.2:** `stepJobSummaryLookup` and `rerunWhileBusy` | `4e56c6ca1ee`, `412e0724f15` | Nothing |
| **3. Paused counts as settled:** tabs, slower polling, jobs bar text | `1685c14d459` and the baseline tests | 1 |
| **4. The open page follows a resume or cancel:** Steps tab, opened steps, Debug tab | `dda78843476`, `a30e1e63be2` | 2 and 3 |

- **Two PRs instead:** 1 to 3, then 4. Until 4 lands, the Debug tab can be open with old job states.
- **The recommended changes:** the first needs none of these PRs. The second fits in 4, whose updates keep the headers of collapsed steps current. Together they could also be a PR of their own after 4.
- All of them need the parent branch first.

## Scopes considered

### As implemented

With only paused jobs left, the page is settled: **Debug**, **Report** and **Export** work, **Cancel** stays, and polling slows down. The **Steps** and **Debug** tabs follow when the user resumes or cancels jobs.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, and the page stays right after the user acts</li><li>Reviewed twice by Codex and twice for structure</li><li>Uses 26.2's helpers, which makes merging easier</li></ul> | <ul><li>After a resume, a mapped step can say "successful" with jobs still to run. The Steps tab now follows the jobs, so users see this live</li><li>Collapsed steps still poll, though their headers no longer need it</li></ul> |

### Both changes (recommended)

As implemented, plus the right state for unfinished mapped steps, and step details only for opened steps.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes a wrong "successful" in every kind of run, in the function where the branch added the "deleted" rule</li><li>Removes what the performance review called the biggest remaining cost on the page</li><li>The branch already makes collapsed steps wait after a resume; this makes that the rule for all loading</li><li>No new conflicts in later releases</li></ul> | <ul><li>Both change runs without paused jobs</li><li>Opening a step shows a short loading message the first time</li><li>A third round of review for a branch that was nearly done</li></ul> |

<details><summary>What to change</summary>

**1. The state of an unfinished mapped step.** In `getStepStateFromJobStates` in `useInvocationGraph.ts`:

- The cause: for a mix such as `{ok, new}` or `{new, queued}`, no rule matches. The step then gets its `populated_state`. That's "ok" once all its jobs exist, whether or not they have run, and the page shows "ok" as "successful".
- Return "queued" if any job is still in `NON_TERMINAL_STATES`, after the existing rules and before the "deleted" rule. The "deleted" rule then no longer needs its own check for unfinished jobs.
- "running", "paused" and "error" still win, and steps whose jobs are all "new" or all "queued" stay as they are.
- A job in "stop" is finishing early. It falls through to "successful" today. "running" fits it better than "queued".
- Test at least `{ok, new}`, `{new, queued}` and `{deleted, queued}`. `dev`'s `useInvocationGraph.test.ts` has no case with mixed states, so none of them contradicts this.

**2. Details only for opened steps.** In `WorkflowInvocationStep.vue`:

- Reading `stepDetails` is what sends the request. Let it be `null` while the step is collapsed. Nothing in the header uses it.
- `pollStepUntilTerminal` must then poll only if `stepIsTerminal` is `false`. It now also goes on for `null`, so a step that was closed again would keep polling.
- It should also not set a timer after the step is closed or removed. The last reviews noted that older gap.
- The spinner in a collapsed step's header no longer shows. It only said that the step's details were loading.
- Update the comment in `Workflow/Invocation/Graph/WorkflowInvocationSteps.vue`. It says that all steps are fetched so that their headers stay current. The headers now come from the page's own poll.
- The unit test "loads jobs that changed while it was collapsed once it's opened" expects a request while collapsed, so it has to change. Add one that counts no requests for collapsed steps, and one that closing a running step stops its polling.
- The diagram on the **Overview** tab always shows its step opened, so it stays the same.

</details>

<details><summary>Merging forward</summary>

Conflicts in the client and in `lib/galaxy_test`, from trial merges:

| Merge into | As implemented | With both changes |
| --- | --- | --- |
| `release_26.1` | 8 | 8 |
| `release_26.2` | 15 | 15 |
| `dev` | 29 | 29 |

- These include the parent branch's conflicts.
- On `dev`, the tabs of an opened step also depend on `stepDetails`. After merging, run `WorkflowInvocationStepSelection.test.ts`, which closes and reopens a step.

</details>

### Only the state of unfinished mapped steps

The first change without the second.

| Pros | Cons |
| --- | --- |
| <ul><li>About 5 lines, and the one that users can see is wrong</li><li>Almost no risk</li></ul> | <ul><li>A 50-step run still sends 50 requests when the Steps tab opens</li><li>The comment that explains those requests is out of date because of this branch</li></ul> |

### Keep an opened mapped step's list right when its rerun fails too

If a job is rerun and fails again between two polls, the counts are the same and the step keeps listing the old job. Not recommended.

| Pros | Cons |
| --- | --- |
| <ul><li>The list would always show the newest job</li><li>More likely than it sounds: with paused jobs left, polls are 10 seconds apart</li></ul> | <ul><li>Needs a request per opened step at each poll, or job ids from the server</li><li>The step's state is right anyway, and reloading the page fixes the list</li></ul> |

### Link the step to the rerun job

After a failed plain job is rerun successfully, the page still says "1 failed". Gets its own row.

| Pros | Cons |
| --- | --- |
| <ul><li>The page would show that the rerun worked</li></ul> | <ul><li>A server change that also affects reports, exports and metrics</li><li>This branch changes only the client, and is right without it</li></ul> |

### Findings 17 and 20

A failure message uses the inner workflow's step numbers, and a subworkflow stays gray in the diagram. Both have their own work.

| Pros | Cons |
| --- | --- |
| <ul><li>Same page, and 20 is in `useInvocationGraph.ts`</li></ul> | <ul><li>Neither depends on paused jobs</li><li>20 needs a decision on what state a subworkflow has</li><li>Would duplicate work that's planned</li></ul> |

### Follow a run after its last paused job is gone

Keep polling finished runs slowly, in case the user reruns a job.

| Pros | Cons |
| --- | --- |
| <ul><li>An open page would never be out of date</li></ul> | <ul><li>Every open page of a finished run would send requests without end, which the issue complains about</li><li>A reload does the same</li></ul> |

### Smaller things on the page

Load metrics again after a resume, keep an unsent report when a rerun removes the last failure, or offer to resume paused jobs.

| Pros | Cons |
| --- | --- |
| <ul><li>Each would help someone who keeps the page open</li></ul> | <ul><li>Metrics: affects all running jobs, and 26.2 loads them in another way</li><li>Report: rare, and there's nothing left to report</li><li>Resume: a new feature that needs a design</li></ul> |

### Contract to the original scope

Go back to [the alt branch](../../alts/original_scope.md): the settled page and a current **Debug** tab, without the Steps tab, opened steps or the "deleted" rule.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue as written</li><li>Fewer files to review and merge forward</li></ul> | <ul><li>After a cancel or resume, the Steps tab still says "paused"</li><li>Its update code differs from 26.2's, and lacks the later fixes</li><li>Skipped steps are polled without end</li></ul> |

### Contract: leave out the groundwork from 26.2

Drop `rerunWhileBusy` and `stepJobSummaryLookup`, and keep the behaviour.

| Pros | Cons |
| --- | --- |
| <ul><li>About 150 fewer lines, 100 of them tests</li></ul> | <ul><li>Brings back overlapping updates, or a custom fix for them</li><li>The same lookup would be written twice again</li></ul> |
