Run via Opus 5.6 at low effort.

# Performance challenges

Nothing to fix. The step lookups by `order_index` send no requests, and on a 300-step workflow they add little to what each poll already costs.

## Step lookups

Each lookup now searches the list of steps, so looking up every step takes time proportional to the square of the step count. Measured with 300 steps, every 3-second poll:

| Where | By position | By `order_index` |
| --- | --- | --- |
| Invocation graph update (`useInvocationGraph`), no job changes | 204 to 217 ms | 203 to 205 ms |
| **Steps** tab, one lookup in each of 300 steps | 71 to 101 ms | 114 to 123 ms |
| One computed value that looks up all 300 steps, as on the **Debug** tab | 3 ms | 9 ms |

- **Graph:** the 300 searches take 3 ms of the roughly 200 ms, less than the variation between runs. When job states changed, it took 205 to 220 ms before and 211 to 212 ms now. The loop already converts the whole jobs summary to JSON twice for every step, which also grows with the square of the step count. That is in `release_26.0` too.
- **Steps tab:** this is the largest increase, 13 to 52 ms. It only repeats while the invocation is still being scheduled, because after that the page stops fetching the invocation again.
- **Debug tab:** it only opens once all jobs are done, so nothing there repeats with polling. It searches once for every non-input step, and about twice more for each step it lists.
- **100 steps:** every increase is about 3 ms or less.

These are medians of 9 polls, in two rounds, from a throwaway test (removed) with Vue's development build in Node. The graph rows ran the real function from both versions, with loading onto the canvas stubbed out. The other two rows ran only the lookups, not the full components. I also tried 1,000 steps, but the test hit its time limit before giving a number.

## Debug tab requests

Unchanged since the [previous round](earlier_drafts/2/performance_challenges_debrief.md): one `jobs_summary` request of about 90 bytes per subworkflow step each time the tab opens, with 4 database queries each. Ten took 0.3 s on the development server, so there was nothing to fix.

## Possible, not recommended

One shared map from `order_index` to step would remove the searches. It would differ from the code on `dev`, which uses the same searches, to save at most about 50 ms per poll on a 300-step workflow.

The JSON conversion in the graph loop is the bigger cost, and moving it out of the loop would be a small change. It's older than this branch, so it belongs in a separate one.
