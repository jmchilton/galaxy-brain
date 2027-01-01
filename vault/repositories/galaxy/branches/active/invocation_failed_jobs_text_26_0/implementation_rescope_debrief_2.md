# Second re-scope debrief

The [second scope evaluation](earlier_drafts/2/scope_evaluation.md) recommended one more expansion, and it's in: the invocation page finds each step by its `order_index` instead of its position in the list.

- **Problem:** a step that never started has no invocation step, so every step after it showed another step's jobs. In the new test's run, the **Debug** tab didn't list the second failed step. Reproduced in a browser: the test fails without the client change and passes with it.
- **When it happens:** a step waits for another without using its output ("run after"), and the first one fails or the run is cancelled.
- **Code:** seven one-line lookups in six client files, the same as on `dev` (`b56b84bbbd3`, `9ff065438d4`).
- **Test:** `test_debug_tab_lists_failed_steps_after_step_never_started`, with the `WORKFLOW_WITH_STEP_NEVER_STARTED` fixture and a screenshot. The evaluation's example workflow didn't show the bug, because Galaxy sorts the waiting step last; the fixture has one more step in between.
- **Cost:** one small conflict in 26.2, described in [index.md](index.md).
- **Left by position:** two places, explained in the [review](subagents/rescope_2_review.md).
- **Previous version:** [`alts/first_rescope.md`](alts/first_rescope.md).
