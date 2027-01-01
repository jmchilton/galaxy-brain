# Test challenges debrief

Run via Opus 5.6 at low effort.

The newest E2E test now checks more of the `order_index` change. The older tests are kept as they were; the [previous round](earlier_drafts/2/test_challenges_debrief.md) still holds for them.

**`test_debug_tab_lists_failed_steps_after_step_never_started`:** it only checked which steps the Debug tab lists, which is one of the seven changed lookups. It now checks two more:

- the second failed step says "failed" (`useInvocationGraph.ts`)
- opening it shows its job's tool (`WorkflowInvocationStep.vue`)

Without the client change the test still fails earlier, at the missing second step. I worked out from the code that the new checks would fail if only their own lookup were reverted; I didn't run that.

**Lookups without a test:** the step opened from the graph (`InvocationGraph.vue`), and the step details in invocation messages (`WorkflowInvocationError.vue`, and two in `useInvocationMessageStepData.ts`). They are the same one-line change, already on `dev`. Unit tests would need mocked stores and mostly repeat the lookup, so I added none.

**Results:** both Debug tab tests pass under Playwright. The new test's first run failed because my tool name check was too strict: the page's text includes a hidden "Copy Tool ID". It passed once that was fixed. I ran nothing else. The branch still merges cleanly into 26.1, and into 26.2 with only the accepted conflict.
