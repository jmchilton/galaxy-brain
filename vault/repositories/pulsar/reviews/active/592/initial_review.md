# PR #592 initial review — default profile

- Profile: `default` (`_shared/reviewers/default.md`)
- Model: Claude Opus 5.5, effort: medium
- Reviewed commit: `4f8cfa0c5f001683deaccf9ed5577b2a93f19c6f`

## Verdict

Approve after one fix. The core change is sound: a missing output in server-side postprocess no longer goes through the `postprocess_action_*` backoff. The existence check sits at the right layer (`PulsarServerOutputCollector.collect_output`, before the transport). It keeps `_transfer_errors` attribution intact, respects cancellation, and the per-directory wait and the non-zero-exit skip are well tested. Reusing #589's helper through `pulsar.client.util.retry_missing_source` is a reasonable fit for both callers. Imports are at module top. The PR's tests (`staging_post_test.py`, `stateful_test.py`, `client_staging_test.py`) pass locally, 95 passed.

The problem is the late commit `d3a0f9be` ("Still collect an exact from_work_dir name missing from the listing"). The PR body doesn't describe it, and it brings back a divergence from Galaxy's `from_work_dir` semantics that master (#594) had fixed by accident for exact names.

## Bugs

### P2 1 — Exact `from_work_dir` name missing on Pulsar drops the regular-path output Galaxy would keep

`ResultsCollector.__collect_working_directory_outputs` (`pulsar/client/staging/down.py`) now attempts an exact `from_work_dir` source even when Pulsar's listing doesn't have it. It then unconditionally removes `output_file` from `output_files`. When the source really is missing, the from_work_dir attempt is an allowed failure, and the output the tool wrote to its regular path is never collected. Galaxy's job script only copies a `from_work_dir` source over the output when the source exists (`if [ -f src ]; then cp ...; fi`), so Galaxy keeps the regular output. On master (after #594), an unlisted exact name fell through to `continue` and the regular output was collected, matching Galaxy.

Reproduced with a scratch test modelled on `test_collect_globbed_workdir_output_needs_exactly_one_match`. The setup is an exact source `out.txt` that is not written, a regular `dataset_1.dat` that is written, and the `copy` action with `output_collection_retries: 0`. The test passes on `origin/master` (`6d625e15`) and fails on the PR head: the Galaxy output doesn't exist, and the only log is "Allowed failure collecting output 'out.txt'".

The commit's own rationale is that NFS may hide the source, so it should still be attempted and re-checked. That rationale is fine. The fix is to keep the regular output as a fallback when that attempt finds no source. One way: when the exact name is absent from the listing, remove `output_file` from `output_files` only if the from_work_dir collection did not end in a missing-source allowed failure. Note that `PulsarServerOutputCollector.collect_output` returns `None`, so `_attempt_collect_output`'s boolean can't be used as-is on the server side. Order still matters: a found source must win over the regular output, as in Galaxy. Add exact-name rows to the parametrized glob test, covering a missing source with the regular output written, and a source present in the listing. The glob test only exercises `stray.*.txt` today, which is why nothing caught this.

### P3 1 — Same commit brings back a per-output wait on Galaxy-side copy/hardlink for tools that failed

On master, an unlisted exact `from_work_dir` name with `copy`/`hardlink` was skipped at once. With `d3a0f9be` it goes through `retry_missing_source` in `JobClient._collect_output`: 2 s × `output_collection_retries` per missing output, whatever the exit code. Galaxy-side has neither the per-directory memo nor the non-zero-exit skip that this PR adds server-side. A killed job with 4 missing from_work_dir outputs collected by Galaxy now waits 24 s in the Galaxy job handler, where master waited 0 s. This is the cost the PR removes on the Pulsar side (item 5 in its body defers Galaxy-side parity to a follow-up, but that wait didn't exist on master for unlisted names). Either describe and accept the trade-off in the PR body, together with `d3a0f9be` itself, which the body never mentions, or skip the retry on the Galaxy side when the job's return code is non-zero. Galaxy's runner gets the return code in the final status, but `finish_job` only receives `job_completed_normally` (the staging outcome, not the exit code), so this would need the return code threaded through. The latter would also make the two `output_collection_retries` paths behave the same way.

## Notes (not findings)

- Helper fit: on the server, `retry_missing_source` is used as an existence poll (`require_output_unless_cancelled` raises `FileNotFoundError` from an `os.path.exists` check). On the client, it wraps the real copy, so the copy's own error is the signal. Both fit the `operation`/`source`/`retries` signature. A dedicated `wait_for_file(path, retries, stop=...)` would read more directly, but it isn't worth a second abstraction for two callers.
- `_tool_failed` treats the `"__unknown__"` sentinel and missing return codes as "not failed", so those jobs keep the re-checks. That is correct, and it is covered by the `stateful_test.py` parametrization.
- `__stage_out_transfer_metrics` passes `output_collection_retries=0`, consistent with its no-retry comment.
- The Galaxy side clamps a negative destination parameter to 0, while the server side rejects a negative manager option. The PR description explicitly calls out this asymmetry, so it isn't relitigated here.
