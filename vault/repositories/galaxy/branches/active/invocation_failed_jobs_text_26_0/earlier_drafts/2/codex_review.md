# Codex review

Run via gpt-6.2-sol at high effort.

Codex read `3b2b73e7159` and reported two findings. Acted on the first, for the code this branch adds: subworkflow steps are now matched by `order_index`, not by position.

Not acted on:

- **The rest of the page still matches steps by position on 26.0.** The tool steps in the Debug tab, the graph and the step details can be off by one if a run is cancelled before an earlier step was scheduled. That predates the branch, and `dev` already uses `order_index` in the Debug tab (`9ff065438d4`).
- **Cancelled mapped jobs can be missing from the counts.** If a run is cancelled while a mapped step is still creating jobs, the server leaves that step's jobs out of the summary (`fetch_job_states` in `managers/jobs.py`). The bar then says "0 of 0 jobs". It's a server problem that predates the branch. I read the code but didn't reproduce it.

<details><summary>Findings</summary>

1. **P1, `WorkflowInvocationFeedback.vue:100`: a subworkflow's failure can be shown on the wrong step.** The API returns only the steps that were scheduled. If step 2 was still waiting when the run was cancelled and step 3 had failed, the steps are `[0, 1, 3]`, and the tab shows step 2 as failed. **Confirmed**, fixed for subworkflow steps.
2. **P2, `managers/jobs.py:1795`: jobs deleted before a collection step finished scheduling aren't counted.** `fetch_job_states` counts mapped jobs only once their group's `populated_state` is `ok`, and cancelling doesn't set it. Left alone, as above.

Codex's sandbox didn't start, so it read the files from GitHub at that commit and ran no tests.

</details>
