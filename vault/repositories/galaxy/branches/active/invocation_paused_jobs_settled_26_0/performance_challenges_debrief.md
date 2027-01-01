# Performance challenges, third round

Run via Opus 5.6 at low effort.

Round 2's fixes still hold in the rewritten code, and collapsed steps now send nothing. I found and fixed one new problem: if a run's input datasets couldn't be loaded, the page asked for every one of them again at each poll.

## Requests

| | Parent branch | This branch |
| --- | --- | --- |
| Opening the **Steps** tab, 50 running steps: requests for step details | 95 | 0 |
| The same steps, all collapsed, for 30 seconds | 465 | 0 |
| One of the 50 steps open, for 30 seconds | not measured | about 10 |
| Opening a run with 30 inputs | 30 | 30 |
| 30 inputs that can't be loaded, 10 polls with the **Steps** tab open | 0 | 10 (305 before the fix) |

On top of these, the page sends its own two requests per poll, as before.

- **Opening and closing a step quickly** doesn't start a second poll. After seven clicks, an open step still sent 10 requests in 30 seconds.
- **Polling stops** when a step is closed, when all jobs are done, and when the page is closed.
- **Paused jobs:** with 50 paused steps, the page polled 3 times in 30 seconds and the steps sent nothing. After the jobs were resumed, the steps still sent nothing.
- **Subworkflows:** with 20 in the **Debug** tab, 10 polls in which only other jobs changed sent no requests. When a job inside one of the 5 unfinished subworkflows changed, the tab asked for those 5 and not for the 15 that were done.

## Processor time

Updates are as cheap as after round 2. Times are medians per poll, and the ranges cover different runs:

| | After round 2 | Now |
| --- | --- | --- |
| Updating 300 steps | 3 to 5 ms | 3 ms |
| Updating 1,000 steps | 14 to 24 ms | 11 to 16 ms |

About half of this is the test handing over the new data. Round 2's debrief has lower numbers because it was measured differently. With the **Steps** tab drawn, a poll in which one step changed took 11 ms for 300 steps and about 54 ms for 1,000.

## The fix

An input that fails to load is tried again at the next poll. This branch did that for every failed input, so 30 inputs that the user has no access to meant 30 requests every 3 seconds while the run wasn't done. It would also add requests when the server is already refusing them for being too many.

Now an update stops asking for inputs after the first one that fails (`useInvocationGraph.ts`). The other steps still update, and inputs that failed for a passing reason still load later. If one input always fails, the inputs after it aren't loaded. That was already so in the parent branch.

This is probably rare: it needs a run that is still going and inputs that the viewer can't see.

## Tests

- **Changed:** the test for an input that can't be loaded now has two such inputs, and checks that one update asks for only one. It fails without the fix.
- **Unit tests:** all 65 in the `WorkflowInvocationState` and `Workflow/Invocation` folders, and for `useInvocationGraph` and `sharedPromise`, pass. ESLint and Prettier pass.
- **Type check:** passes with the final code.
- **Not run:** browser tests. The fix only matters when an input fails to load, which they don't cover.

## How it was measured

With temporary unit tests and a mocked server, now removed. I ran the same tests on the parent branch and on round 2's code. The machine was busy, so small differences in times mean nothing. Nothing was measured on a real server.

## Still there

- **An open step with many jobs** loads its whole list of jobs every 3 seconds until they're done. The parent branch does this too, and for collapsed steps as well.
- **Many unfinished subworkflows:** the **Debug** tab asks for each of them whenever a job inside any of them changes. Avoiding that needs a server change.

The branch changes no server code, so there are no database queries to check.
