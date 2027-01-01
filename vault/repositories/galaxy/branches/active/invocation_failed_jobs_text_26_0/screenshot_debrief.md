Run via Opus 5.6 at low effort.

# Screenshot debrief

Screenshots successfully obtained. They come from the Playwright run of all of `test_workflow_invocation_details.py` at `ae423c86e61` (4 passed). I looked at all eight it took and kept the three that show this branch's changes, in `screenshots/`.

| Screenshot | Caption | What a PR reader should see |
|---|---|---|
| `invocation_progress_with_failed_jobs.png` | The jobs progress bar says how many jobs failed | Under the title, the second bar reads "1 failed, 4 of 4 jobs finished." Before, it read "4 of 4 jobs complete." |
| `invocation_debug_failed_subworkflow.png` | The Debug tab lists a subworkflow step with a failed job | "Step 3: failing_subworkflow", red and marked "failed". The working subworkflow, step 2, isn't listed. The sentence above it now says "failed or deleted job". |
| `invocation_debug_step_never_started.png` | The Debug tab lists every failed step when an earlier step never started | Both failed steps, 2 and 5. Step 4 never started, as the message at the top says. Before, step 5 was missing. |

In the first one, crop to the header for a PR. The graph below it has overlapping steps, because the test workflow has no step positions, and there's a leftover tooltip on the left. Neither comes from this branch.

## Not kept

- `invocation_steps_view_with_failed_jobs_debug_landing.png`: **misleading.** It's taken before the failed steps load, so the Debug tab looks empty. Earlier runs have the same problem.
- `invocation_steps_view_with_failed_jobs_debug_job_expanded.png`: taken while the step's details were still fading in.
- `invocation_steps_view_with_failed_jobs.png`, `invocation_steps_view_with_failed_jobs_failed_jobs_list.png`: only the progress bar is new, and the first screenshot above shows it.
- `invocation_step_jobs.png`: a run without failures. Its text is unchanged ("2 of 2 jobs complete.").

## Optional test change, not made

In `test_invocation_step_jobs_with_failed_jobs`, wait for `invocations.step_title(order_index=1)` to be visible before the `debug_landing` screenshot. These lines are older than this branch, and nothing above depends on them.

No screenshot shows the "deleted" wording, because no E2E test cancels a run. Unit tests cover the text.
