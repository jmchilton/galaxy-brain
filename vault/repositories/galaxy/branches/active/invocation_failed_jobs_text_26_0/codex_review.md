# Codex review

Run via gpt-6.2-sol at high effort.

Codex read `3549e0f2271` and reported three findings. I changed nothing for them:

- **A paused job hides the Debug tab.** True, and tracked separately: the client treats paused jobs as still running.
- **Jobs of a mapped step that was cancelled while creating them aren't counted**, so the bar can say "0 of 0 jobs". Also reported in the [last round](earlier_drafts/2/codex_review.md). It's in the server's `fetch_job_states`, it predates the branch, and nobody has reproduced it.
- **One label in `WorkflowInvocationStep.vue:213` is still looked up by position.** Left because changing it would conflict with 26.1 and 26.2. It only names the inputs of a subworkflow that hasn't started, and `dev` has the fix.

<details><summary>Findings</summary>

1. **P1, `WorkflowInvocationState.vue:141`:** a failed job in a subworkflow followed by a step that uses its output leaves that step paused. The bar reports the failure, but the Debug tab stays hidden.
2. **P2, `managers/jobs.py:1795`:** mapped jobs count only once their group's `populated_state` is `ok`.
3. **P2, `WorkflowInvocationStep.vue:213`:** `source_step` is an `order_index` but is used as a position. Codex suggests one shared lookup for all of these. The branch uses the same inline lookups as `dev`, so that it merges more easily.

Codex's sandbox didn't start, so it read the files from GitHub at that commit and ran no tests.

</details>
