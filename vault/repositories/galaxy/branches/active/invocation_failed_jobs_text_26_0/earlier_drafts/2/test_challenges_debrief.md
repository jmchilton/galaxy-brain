# Test challenges debrief

Run via Opus 5.6 at low effort.

No code changes. The [first pass](earlier_drafts/1/test_challenges_debrief.md) still holds for the progress text, so this one is mostly about the Debug tab commit.

| Test | Outcome |
| --- | --- |
| `jobsProgressText.test.ts` (5 unit tests) | Kept. Plain job counts, no mocks. The two baseline tests expect the old wording, the other three the new |
| `test_debug_tab_lists_subworkflow_with_failed_job` (E2E) | Kept. Without the Debug tab change, no step is listed and it fails waiting for the failing subworkflow |
| `test_invocation_step_jobs_with_failed_jobs` (E2E) | Kept, checks the progress text on the real page |

**No unit test for the Debug tab, agreed.** Mounting it would take a mocked store and API for what the E2E test shows on the real page.

**Not tested:** a subworkflow whose jobs were only deleted, shown as "deleted". That needs a run cancelled at the right moment, and a unit test of `failedSubworkflowStep.ts` would only repeat its one condition. The counts behind it are tested through the progress text.

**One weak spot:** the check that the working subworkflow isn't listed could pass before its summary has loaded. It now comes first in the workflow, so its summary is requested first, which makes that unlikely.

**Results:** all 29 unit tests in `WorkflowInvocationState/` pass. Both E2E tests pass under Playwright with the subworkflows swapped, and the new screenshots look right: only "Step 3: failing_subworkflow" is listed, in red as "failed". The branch still merges cleanly into 26.1 and 26.2.
