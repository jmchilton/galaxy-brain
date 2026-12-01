# Test challenges review: PR #592

- Profile: generic_test_challenger
- Model: Claude Opus 5.5, effort: medium
- Reviewed commit: `4f8cfa0c5f001683deaccf9ed5577b2a93f19c6f`
- Details: [test_challenges_debrief.md](test_challenges_debrief.md)

**Verdict:** the tests are strong and behavioural. They run through `postprocess()` with a real `RetryActionExecutor`, and the stateful test is end to end. They mock only sleeps, and every new test except the two declared guards is red on master. I'd drop none of them. There is one coverage gap and one stale claim in the description.

The PR's 3 test files pass at the head: 10, 50 and 35 tests.

## P3 1: The `staging_needed` guard on the new wait is untested

`PulsarServerOutputCollector.collect_output` only runs `_wait_for_output` when `action.staging_needed` is true. I deleted that guard, so every action waits, and all 111 tests in `staging_post_test`, `stateful_test`, `client_staging_test`, `staging_failure_test` and `staging_metrics_test` still passed. A `none` or `rewrite` output on a shared filesystem would then do a stat plus the NFS wait. If the file is missing, it raises `FileNotFoundError`, where before it was a no-op, and a regular output would fail the job.

**Fix:** add one `staging_post_test` case. Collect a missing output with a `NoneAction` and assert that `nfs_sleep` is not called and nothing is raised.

## P3 2: The PR body's red-on-master claim is stale after #594

The PR says the new tests fail on master because "the missing output gets 10 executor retries". On current master (`6d625e15`, which includes #594), an exact `from_work_dir` name missing from the listing is skipped before it reaches the executor. `test_missing_work_dir_output_is_not_retried_by_the_backoff_executor` passes its `executor.retried == []` and `backoff_sleep` assertions on master. It is red there only because of the new NFS sleep count.

Only `test_missing_regular_output_still_fails_collection` still shows the 10 retries on master. The Change list also doesn't mention `d3a0f9be`, which brings back the attempt for exact names via `_is_glob` in `down.py`, or its client test. That change is what makes the server-side `from_work_dir` tests meaningful.

**Fix:** update the PR body's Tests and Change sections.

## P3 3: `_RecordingExecutor`'s docstring misdescribes the default (optional)

The docstring says "The postprocess executor as production configures it". The values (`max_retries=10`, `interval_start=2`, …) are usegalaxy.org Jetstream2's settings. Pulsar's default postprocess executor does not retry.

**Fix:** reword it to something like "configured like usegalaxy.org's Jetstream2 Pulsar".
