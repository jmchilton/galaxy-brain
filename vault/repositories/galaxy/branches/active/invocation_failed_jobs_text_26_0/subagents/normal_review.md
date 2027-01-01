# Normal review

Run on the first implementation (`c4e6d03a852`). Acted on both findings: deleted jobs are now counted apart from failed ones in the text.

Not acted on:

- `stop` counts as finished while the job is still stopping, `stopped` never counts as finished. Both predate the branch.
- `failed` isn't in `ERROR_STATES` on 26.0, so such a job wouldn't count as finished. Later releases fixed that, and no route from an invocation to that state was found.

<details><summary>Review</summary>

1. **Medium: cancelling a run says its jobs "failed".** `ERROR_STATES` includes `deleted` and `deleting`, and Cancel sets every unfinished job to `deleting` (`lib/galaxy/model/__init__.py:10003`). A user who cancels with 3 of 8 jobs unfinished would read "3 failed, 8 of 8 jobs finished." The page's graph, step headers and job filter call these jobs "deleted" (`useInvocationGraph.ts:59-66`, `InvocationStepStateDisplay.vue:26`). Count them separately.
2. **Nit: the failure count was computed twice**, also in `stateCounts.errorCount`. Moot after 1.

Correct alone or mixed: ok, skipped, error, new, queued, running, waiting, resubmitted, error with paused, no jobs, still scheduling. Dropping `|| 0` is safe, as `numTerminal` always returns a number.

The only other assertion on the text is `test_workflow_invocation_details.py:34`, a run without failures. No mention in `doc/`. The bar only renders on the full page. No tests were weakened. Merges cleanly into 26.1 and 26.2, conflicts on `dev`.

</details>
