Run via Opus 5.6 at low effort.

The failed-jobs E2E test now waits for the workflow graph before its new screenshot, which could show "Loading Invocation Graph...".

- **Changed:** added an `invocations.graph` target to `navigation.yml` and used it for the wait. Amended into the second commit, now `6acddf8f261`. It still merges cleanly into 26.1 and 26.2.
- **`schema.ts`:** I added the one matching line by hand. The checked-in file is out of date, so regenerating it rewrites most of it.
- **Tested:** the test passed once under Playwright, and the new screenshot shows the graph. An earlier run without the wait also showed it, so this one pass doesn't prove the race is gone. I didn't run it under Selenium. The `schema.ts` line was added after the run; it only affects types.
- **Left alone:** the new assertion already uses a navigation target and retries, has no sleep, and is used once, so it needs no shared helper or DOM changes. `test_job_details` still has a sleep before a screenshot; this branch doesn't change that test.
