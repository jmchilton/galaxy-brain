# Performance challenges, second round

Run via Opus 5.6 at low effort.

The code added since the first round sent many more requests than it needed to. I fixed four problems. The worst: with the **Steps** tab open, resuming 50 paused steps would have sent about 1,000 requests a minute, even with every step collapsed. Now it sends none until a step is opened. The branch's head is now `c3dca971abf`.

| | Before this round | Now |
| --- | --- | --- |
| 50 collapsed steps, paused jobs resumed: requests in 30 seconds | 550 | 0 |
| Opening a run with 30 input datasets: requests for the inputs | 78 | 30 |
| Updating a 300-step workflow: processor time per poll | 14 ms | 1.5 ms |
| Updating a 1,000-step workflow: processor time per poll | 160 ms | 7 ms |
| **Debug** tab: requests per subworkflow when only jobs outside subworkflows changed | 1 | 0 |

"Before" is this branch before this round, not the parent branch.

## What changed

- **Collapsed steps wait until they're opened** (`WorkflowInvocationStep.vue`). Each loaded its jobs again when they changed, and then every 3 seconds until they were done. A collapsed step only shows its header, which comes from the page's own poll.
- **Each input is asked for once at a time** (`useInvocationGraph.ts`). A poll that came while the inputs were still loading asked for the remaining ones again.
- **Steps are looked up directly** (`useInvocationGraph.ts`). For every step, each poll searched the whole list of steps and the whole list of job states. I kept the update on every poll, because skipping it caused a bug that the last review found.
- **The Debug tab only asks about subworkflows when a job inside one changed** (`WorkflowInvocationFeedback.vue`). The page already has the job states of steps in subworkflows. It doesn't know which subworkflow each belongs to, so it still asks for every one that has failed or unfinished jobs.

## Tests

- **New:** two unit tests count requests, one for collapsed steps and one for subworkflows. The existing test for a slow input now also checks that the input is asked for once. Each fails without its fix.
- **Weaker than before:** the slow-input test was written to catch an update that uses old job states. Now that updates share the request, a later update would correct that, so the test may no longer catch it. Users wouldn't see the problem either.
- **Unit tests:** all 47 in the `WorkflowInvocationState` folder pass. So do Prettier, ESLint and the type check.
- **Browser tests:** both tests for paused jobs pass under Playwright with the final code. The one that cancels failed in the first run: the list of invocations took over 20 seconds to appear, before the changed code was used. The machine was busy, and the test passed when run again. I didn't run the file's other four tests, or Selenium.

## How it was measured

The numbers come from temporary unit tests with a mocked server, which I removed. Times are medians of 41 polls in Node with Vue's development build, and were about the same in two runs. For the inputs, each answer took 20 ms and job states arrived every 150 ms. That is faster than real polls, so it shows the problem more than its usual size.

The subworkflow row is what the code does and what its test checks with one subworkflow. I didn't measure it on a real server.

## Still there

- **Opening the Steps tab sends one request per step,** and steps with unfinished jobs then ask every 3 seconds, collapsed or not. The parent branch does this too. It's the biggest remaining cost on the page, and loading steps only when they're opened would fix it. I left it alone because it changes every run, not only those with paused jobs.
- **A workflow with many subworkflows:** while resumed jobs inside them run, the **Debug** tab can send one request per unfinished or failed subworkflow every 3 seconds. Avoiding that needs a server change.
- **The Debug tab's list of failed steps** still searches the whole list for every step. That code is the parent branch's.
- **The graph on the Overview tab** also updates itself every 3 seconds while the run isn't done, as before. That's now cheap, so I left it.

The branch changes no server code, so there are no database queries to check.
