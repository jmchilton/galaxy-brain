# Codex review, third round

Run via gpt-6.2-sol at high effort.

Codex reported four problems and nothing in the two newest commits. I checked each against the code. **Three were already reported in round 2 and are left as they are. The fourth is new and went to the structural review.**

**Not acted on, for the same reasons as in [round 2](earlier_drafts/2/codex_review.md):**

- **A report draft is lost when a rerun removes the last failed job.** **Debug** is then no longer available, because the run has nothing left to report.
- **A subworkflow's change can be missed while the Debug tab's first request for it is under way.** The change must arrive within that one request. Opening the tab again fixes it.
- **An opened mapped step keeps listing the old job when its rerun fails too, between two polls.** The numbers the page compares are then the same. Reloading the page fixes it. A real fix needs another request per opened step, or job ids from the server.

**Passed on:**

- **The diagram on the Overview tab now updates in two ways:** with the page's polls, and with its own timer every 3 seconds. The timer is older. The structural review decides whether it can go.

<details><summary>Review</summary>

Codex read the 18 changed files at `fd077299fa8` and the code around them. It read them on GitHub, because its local sandbox didn't start, so it ran no tests. The order is its own.

1. **P1, certain. Rerunning the last failed job discards the open Debug report draft** (`WorkflowInvocationState.vue:168`). When the error count reaches zero, the page removes the component that holds the draft.
2. **P2, certain. A subworkflow cancellation can be missed while its summary is loading** (`WorkflowInvocationFeedback.vue:76`). The watcher only asks again for subworkflows whose summary is there already.
3. **P2, certain. An expanded mapped step can keep showing the old job after a rerun** (`WorkflowInvocationStep.vue:136`). The watcher compares job state counts, which don't change if the replacement ends in the same state.
4. **P3, certain. Overview refreshes the same graph through a watcher and a timer** (`useInvocationGraph.ts:111`). With only paused jobs left, the timer goes over every step each 3 seconds, although the page polls every 10.

</details>
