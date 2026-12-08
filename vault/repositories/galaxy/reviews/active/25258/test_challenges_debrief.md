# Test challenge debrief: galaxyproject/galaxy#25258

Reviewed `c44f6e8617d396251937d5656636d24ba48cec43`. Both edited Vitest files pass (93 tests). API and Selenium tests read, not run.

## Each test

| Test | Verdict |
| --- | --- |
| Wizard: emits collection while running | Covered by the new Selenium test; drop |
| Wizard: reports failed when job fails | Mocks a job state the usual failure (bad URL) doesn't produce; move to Selenium |
| Wizard: one failed status poll | Keep; hard to reach in E2E |
| Wizard: retried import reports each failure | Keep; guards watcher reset |
| Wizard: retried import / create clears the error | Keep |
| FormData: drops collection on failure | Stubs the component between the two halves; replace with the Selenium failure test |
| API: workflow on a still-fetching sheet | Keep. Passes on base, but guards the scheduling the PR relies on |
| Selenium: selected while importing | Keep |

## Test plan

1. Add Selenium `test_collection_input_sample_sheet_failed_import`: two URLs, one `test_http_server.get_url(status=404, sleep_ms=...)`. Assert importing message and selection, then the error, no success message, and the input no longer holding the collection. Expected red on the PR.
2. Fix the failure detection, then drop the first two wizard Vitests and the FormData one.
3. Pass `wait=False` in both `get_history_collection_details` calls.
