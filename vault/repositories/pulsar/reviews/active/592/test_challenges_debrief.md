# Test challenges debrief: PR #592

- Profile: generic_test_challenger (Claude Opus 5.5, effort medium)
- Reviewed commit: `4f8cfa0c5f001683deaccf9ed5577b2a93f19c6f`
- Mode: REVIEW_DIRECTORY, so this is a test plan of recommendations. The PR was not edited.

## What was run

- PR head: `test/staging_post_test.py` 10 passed, `test/stateful_test.py` 50 passed, `test/client_staging_test.py` 35 passed. Run one file at a time, in a scratch venv with `PYTHONPATH=.`, because the worktree has no `.venv`.
- Red on current `origin/master`: I copied the PR's test files into a `git archive` of master (`6d625e15`, extracted to its own scratch dir and not a shared worktree) and inlined the two new constants (`2`, `3`), so the tests fail on behaviour and not on a missing import.
  - `staging_post_test.py`: 8 fail and 2 pass (`test_cancelled_job_does_not_wait_for_missing_output`, `test_transient_transfer_errors_are_still_retried`). Both are guards, as the PR says.
  - In `test_missing_work_dir_output_is_not_retried_by_the_backoff_executor`, the assertions `executor.retried == []` and `backoff_sleep.assert_not_called()` **pass on master**. The test fails only on the NFS sleep count. Since #594 (`f7ed3421`), master skips an exact `from_work_dir` name that is missing from the listing, so it never reaches the executor. The PR's `d3a0f9be` restores the attempt. Only `test_missing_regular_output_still_fails_collection` still reproduces the 10 backoff retries on master.
  - `stateful_test.py` and `client_staging_test.py`: all new tests fail on master. Some of them, such as the `104` case, fail only because `client_util.time` doesn't exist there.
- Mutation: I dropped the `if action.staging_needed:` guard in `PulsarServerOutputCollector.collect_output`, so every action waits. All 111 tests in `staging_post_test`, `stateful_test`, `client_staging_test`, `staging_failure_test` and `staging_metrics_test` still pass.

## Per-test challenges

| Test | Verdict |
|---|---|
| `test_missing_work_dir_output_is_not_retried_by_the_backoff_executor` | Keep. Behavioural, runs through `postprocess()`, real executor. Its no-backoff assertions don't discriminate against current master (see above). They still guard against reverting `_wait_for_output` while keeping `d3a0f9be`. |
| `test_work_dir_output_visible_after_nfs_revalidation_is_collected` | Keep. A good side-effect-in-sleep fake, with no mocks of the code under test. |
| `test_several_missing_outputs_in_one_directory_wait_once` | Keep. |
| `test_missing_output_in_another_directory_still_waits` | Keep. Calls the collector directly, which is fine for a per-directory rule. |
| `test_missing_output_retries_are_configurable[0,2]` | Keep. Overlaps slightly with the stateful end-to-end test, but cheap. |
| `test_missing_regular_output_still_fails_collection` | Keep. It calls the collector directly, so it proves the error propagates and is named, not that `ResultsCollector` fails the job. Existing staging-failure tests cover that leg. |
| `test_cancelled_job_does_not_wait_for_missing_output` | Keep as a guard. It passes on master trivially, because master has no NFS sleep. |
| `test_job_cancelled_during_the_wait_skips_the_missing_output` | Keep. |
| `test_transient_transfer_errors_are_still_retried` | Keep. `mock.patch.object(action, "write_from_path", side_effect=...)` wraps the real method, which is acceptable. |
| `stateful_test::test_missing_work_dir_output_waits_output_collection_retries` | Keep. This is the integration-level test the change needs: option parsing, then `_tool_failed`, then postprocess, then the COMPLETE callback. |
| `stateful_test::test_negative_output_collection_retries_is_rejected_at_startup` | Keep. Mirrors the existing `*_max_concurrent` test. |
| `client_staging_test::test_collect_workdir_output_missing_from_listing_is_still_retried` | Keep. It is the only direct test of the `down.py` `_is_glob` change. |
| `client_staging_test::test_collect_workdir_output_with_negative_retries_is_still_copied` | Keep. A real bug regression. |

Nothing tests the implementation directly. No test is silly, and none mocks the code under test. `_RecordingExecutor` is a real `RetryActionExecutor` subclass, not a mock, which is the right shape. No dataclass or no-op rewrites are warranted.

## Test plan (recommendations)

1. **Pin the `staging_needed` guard.** Add a `staging_post_test` case: a missing output collected with a `NoneAction` (or `RewriteAction`) gets no NFS sleep and raises nothing. Without the guard, shared-filesystem (`none`/`rewrite`) outputs that are missing would wait and then fail as `FileNotFoundError`, where before they were a no-op. No current test notices.
2. **Fix the PR body's red-on-master claim.** "The missing output gets 10 executor retries" is true on current master only for the regular-output collector test. The `from_work_dir` tests are red on master because of the new NFS wait and the `d3a0f9be` change. The Change list also omits `d3a0f9be` (`_is_glob` in `down.py`) and its client test.
3. **Optional docstring fix.** `_RecordingExecutor` says it is "the postprocess executor as production configures it". It mirrors usegalaxy.org's Jetstream2 settings (`max_retries=10`). Pulsar's default postprocess executor doesn't retry.

Not recommended: more unit tests for `_tool_failed` branches or `retry_missing_source` clamping. The stateful parametrization (`None`/`0`/`104`) and the client negative-retries test already exercise them behaviourally.
