The split was nearly right, and no new refactoring commit was needed. I moved three tests into the commit whose code they test.

Run via Opus 5.6 at low effort.

The branch's head is now `57cdf26f113`. Its files are identical to the previous head, `6b7c4016aa0`.

## What changed

`useInvocationGraph` started to follow the page's polls in "Keep steps on the invocation page current…", but that commit had no test for it. Three tests of it were in the next commit, "Keep subworkflow steps current…", although they have nothing to do with subworkflows. They check that:

- a step's state shows when its job arrives in the invocation after the job states
- job states that arrive while an input still loads are used
- the other steps still update when an input can't be loaded

They now come with the code (`6ecd6c7c9a0`). They fail on the commit before it. The two tests about subworkflows stay where they were (`c876709307f`). The first commit's message now says that its tests go through the **Debug** tab. The three commits after these two only have new ids.

## The order

1. **Baseline tests:** `26947c5cf57`.
2. **A small fix of its own:** `fee4b13682f`, polling stops when the page is closed. It's older than this branch's problem and could be its own PR.
3. **Preparation:**
   - `4e56c6ca1ee` finds a step's job states in one place. A pure refactoring.
   - `9343945186d` makes updates of the steps safe to repeat. It changes two small things, which its message names.
   - `2375067ef8f` moves the rule for a step's state into its own function. A pure refactoring, new in round 3.
4. **The feature:** `8ae797c3f8b`, `6ecd6c7c9a0` and `c876709307f`.
5. **The later additions:** `7ffe0f5d294` ("queued" steps), `37730b64dce` (details only for opened steps) and `57cdf26f113` (no timer in the diagram).

I compared each message with its diff. All are true. The three pieces marked as copied from 26.2 match it.

## What I left alone

- **The diagram's timer goes last.** It can only go once the steps follow the page, which the feature adds. It also changes behaviour, so it isn't a refactoring.
- **The switch to `useIntervalFn`** stays in "Load the details of an invocation's step only when it's opened". Starting and stopping the polling is what that commit changes.
- **The "deleted" rule for mapped steps** is added in `6ecd6c7c9a0` and changed in `7ffe0f5d294`. The first needs it for cancelled paused jobs, and the second changes the whole rule.

## What was run

- **Unit tests** in `WorkflowInvocationState`, `Workflow/Invocation`, `useInvocationGraph` and `sharedPromise` pass on each of the 11 commits: 33, 34, 34, 40, 44, 47, 55, 57, 62, 65 and 67 tests. This includes the two commits that round 3 didn't run on their own.
- **ESLint and Prettier** pass for the client code changed in each commit.
- **Type check** passes on the seven commits from `9343945186d` to `37730b64dce`. I didn't repeat it on `4e56c6ca1ee`, which passed in round 2, or on the final code, which passed in round 3. I didn't run it on the first two commits.
- **Not run:** the E2E tests, because the final code is the same. They haven't run on the commits in between either.
