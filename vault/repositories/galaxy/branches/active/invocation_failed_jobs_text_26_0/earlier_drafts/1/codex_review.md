# Codex review

Run via gpt-6.2-sol at high effort.

Codex read `388589a1f3d` and reported two findings. Acted on the first: the failed count now comes from the shared `ERROR_STATES`, so the text, the bar's red part and the Debug tab agree on what failed.

Not acted on:

- **A job in `deleting` can still end as `error`, after the page stopped polling.** 26.0 and 26.1 treat `deleting` as finished, and `release_26.2` already changed that. The branch doesn't make it worse: the page would have said "complete" before.

<details><summary>Findings</summary>

1. **P2, `util.ts:54`: `failed` jobs were counted as failed but not as finished.** `failedCount` listed its own states, including `failed`, which the shared lists on 26.0 leave out. `{ok: 7, failed: 1}` read "1 failed, 7 of 8 jobs finished." while the bar showed the job as pending and the Debug tab stayed hidden. **Confirmed**, though no route from an invocation to that state was found. Fixed.
2. **P2, `util.ts:59`: a job is called deleted before its outcome is known.** The job handler can finish a `deleting` job with stderr as `error`. The page has stopped polling by then and keeps saying "1 deleted". Left alone, as above.

Codex couldn't start its sandbox, so it read the files from GitHub at that commit and ran no tests. It read neither the later screenshot wait in the Selenium test nor the fix for finding 1.

</details>
