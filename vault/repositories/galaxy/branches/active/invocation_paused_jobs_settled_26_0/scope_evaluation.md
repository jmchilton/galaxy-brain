# Scope evaluation, third round

**Recommendation: expand, by one very small fix.** Keep everything that's there, and finish what `fee4b13682f` ("Stop polling for job states once the invocation page is closed") started. The page has two polling loops, and that commit fixes only one. The other, which asks for the run's scheduling state, can still go on after the page is closed. It needs one condition and one test. I found nothing else that belongs in this branch.

Run via Opus 5.6 at low effort. This comes from reading the code at `57cdf26f113`, the debriefs and the later releases, plus trial merges and a short script that checks one behaviour of Vue. I didn't reproduce the leak in Galaxy, and ran no Galaxy tests. No code changed.

## Possible Decompositions

The branch adds 1,094 lines: about 310 of client code, and the rest tests and a test workflow. It has 11 commits. Every option needs the parent branch first. I haven't built or tested the pieces on their own.

**Option A: five PRs, one per topic**

| PR | Commits | Added lines | Needs |
| --- | --- | --- | --- |
| **1. Polling stops once the page is closed** (with the recommended fix) | `fee4b13682f` | 28 | Nothing |
| **2. Groundwork:** find a step's jobs in one place, safe updates, the state rule as a function | `4e56c6ca1ee`, `9343945186d`, `2375067ef8f` | 241 | Nothing |
| **3. Paused counts as settled:** tabs, slower polling, jobs bar text | `26947c5cf57`, `8ae797c3f8b` | 314 | 1 |
| **4. The open page follows a resume or cancel** | `6ecd6c7c9a0`, `c876709307f` | 357 | 2, 3 |
| **5. Improvements for every run:** "queued" steps, details only for opened steps, no timer in the diagram | `7ffe0f5d294`, `37730b64dce`, `57cdf26f113` | 193 | 4 |

Until 4 lands, the Debug tab can be open with old job states.

**Option B: two PRs, by who is affected**

1. Runs with paused jobs: PRs 1 to 4 above.
2. Every run: PR 5.

The first fixes the issue completely. The second can wait, or go to a later release.

**Option C: two PRs, the reported problem first**

1. PRs 1 and 3: the smallest fix for the issue.
2. PRs 2, 4 and 5: everything that keeps an open page current.

The first is quick to review, but has the gap in the Debug tab described under option A.

## Scopes considered

### As implemented

With only paused jobs left, the page is settled: **Debug**, **Report** and **Export** work, **Cancel** stays, and polling slows down. The page follows when the user resumes or cancels jobs, steps with jobs left to run say "queued", and only opened steps load their details.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, and the page stays right after the user acts</li><li>Three rounds of review, and the last one found no serious bugs</li><li>The page, its steps and the diagram now all follow the same polls</li></ul> | <ul><li>Fixes a leak in one polling loop and leaves the same leak in the loop right above it</li></ul> |

### Both polling loops stop (recommended)

As implemented, plus the same check in `pollStepStatesUntilTerminal`.

| Pros | Cons |
| --- | --- |
| <ul><li>Finishes a fix that the branch already makes, with the flag it already has</li><li>A leaked loop goes on until the browser tab is reloaded, even after the run is done</li><li>`dev` has this fix, but 26.0, 26.1 and 26.2 don't</li><li>No more conflicts in any later release</li></ul> | <ul><li>Users don't see the leak, only the server does</li><li>It's older than the branch and has nothing to do with paused jobs</li><li>One more change to a branch that was finished</li></ul> |

<details><summary>How it happens, and what to change</summary>

- **When:** the page is closed while a run is still being scheduled and a request is under way. The request then starts a new timer, which nothing clears.
- **Switching tabs counts as closing.** In 26.0, `Analysis.vue` builds the page again for each new address, and each tab has its own. The chance is highest just after the page opens, when it sends its first requests.
- **Why it never ends:** the loop stops when `invocationSchedulingTerminal` is true. After a component is removed, Vue 2.7 no longer updates its computed values, so that one stays false. I checked this with a small script, not with the page. Each leak is one request every 3 seconds.
- **The change:** after the request in `pollStepStatesUntilTerminal`, set the timer only if `unmounted` is false.
- **The test:** like "stops if the page is closed during a request" in `WorkflowInvocationState.test.ts`, but for a run that's still being scheduled.
- **Where:** in `fee4b13682f`, whose message should then name both loops.
- **Found before:** the [first review](subagents/normal_review.md) noted that this loop "has the same gap". No debrief says why it was left.
- **Checking it:** the unit tests of this file are enough. It changes nothing that the browser tests cover.

Conflicts in `WorkflowInvocationState.vue`, from trial merges with and without the change:

| Merge into | As implemented | With the fix |
| --- | --- | --- |
| `release_26.1` | 1 | 1 |
| `release_26.2` | 1 | 1 |
| `dev` | 10 | 10 |

On `dev`, keep its own version of the polling guard (`pollGeneration`).

</details>

### Copy `dev`'s whole polling guard

`dev` (🔀 #24948) uses a counter in place of the flag. It also stops old polls when the same page switches to another run.

| Pros | Cons |
| --- | --- |
| <ul><li>Same code as `dev`</li><li>Covers switching runs too</li></ul> | <ul><li>In 26.0, the run's page is built again when the run changes, so the extra part has little use</li><li>About 40 changed lines instead of 3</li><li>`dev`'s version is mixed with a feature that 26.0 doesn't have</li></ul> |

### Link the step to the rerun job

After a failed plain job is rerun successfully, the page still says "1 failed". Has its own work.

| Pros | Cons |
| --- | --- |
| <ul><li>The page would show that the rerun worked</li><li>More visible now that the page follows a rerun</li></ul> | <ul><li>A server change that also affects reports, exports and metrics</li><li>This branch changes only the client, and doesn't depend on it</li></ul> |

### Findings 17 and 20

A failure message uses the inner workflow's step numbers, and a subworkflow stays gray with a clock in the diagram. Both have their own work.

| Pros | Cons |
| --- | --- |
| <ul><li>Same page, and 20 is in `useInvocationGraph.ts`</li></ul> | <ul><li>Neither depends on paused jobs</li><li>20 needs a decision on what state a subworkflow has</li><li>Would duplicate planned work</li></ul> |

### The gaps that Codex reported again

A report draft is lost when a rerun removes the last failure. A subworkflow's change can be missed during the Debug tab's first request. An opened mapped step keeps the old job if its rerun fails too.

| Pros | Cons |
| --- | --- |
| <ul><li>Each can leave something wrong or lost on an open page</li></ul> | <ul><li>**Draft:** nothing is left to report then, and switching tabs loses it too</li><li>**Subworkflow:** needs a change within one request, and opening the tab again fixes it</li><li>**Mapped step:** needs more requests, or job ids from the server; a reload fixes it</li></ul> |

### Fewer requests for large runs

An opened step loads its whole list of jobs every 3 seconds, and the **Debug** tab asks for every unfinished subworkflow when a job in any of them changes.

| Pros | Cons |
| --- | --- |
| <ul><li>These are the largest costs left on the page</li></ul> | <ul><li>Both need server changes to do well</li><li>The first is older than the branch, which already stops it for collapsed steps</li></ul> |

### Smaller things on the page

Count "stopped" jobs as unfinished, load metrics again after a resume, follow finished runs in case of a rerun, or offer to resume paused jobs.

| Pros | Cons |
| --- | --- |
| <ul><li>Each would help in some case</li></ul> | <ul><li>**Stopped:** the list of states is shared with other pages</li><li>**Metrics:** concerns all running jobs, and 26.2 loads them in another way</li><li>**Finished runs:** every open page would send requests without end</li><li>**Resume:** a new feature that needs a design</li></ul> |

### Contract to the first expansion

Go back to [that alt branch](alts/first_rescope.md): no "queued" rule, no loading on opening, and the diagram keeps its timer.

| Pros | Cons |
| --- | --- |
| <ul><li>Every change is then about paused jobs, or needed for them</li><li>Fewer changes for a release branch</li></ul> | <ul><li>Steps with jobs left to run say "successful" again, and a resume shows this live</li><li>Collapsed steps poll again: 465 requests in 30 seconds for 50 running steps, now 0</li><li>The diagram updates in two ways again</li><li>Loses this round's fix for inputs that can't be loaded, unless it's carried over</li></ul> |

### Contract to the original scope

Go back to [the first version](alts/original_scope.md): the settled page and a current **Debug** tab only.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue as written</li><li>Least to review and merge forward</li></ul> | <ul><li>After a resume or cancel, the **Steps** tab still says "paused"</li><li>Its update code differs from 26.2's and lacks the later fixes</li></ul> |
