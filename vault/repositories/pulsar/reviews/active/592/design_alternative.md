# Design alternative — pulsar#592 round 0

Coordinator analysis (Claude Opus 5.5, medium) of `4f8cfa0c` against `origin/master` `6d625e15` (includes #594). Not yet a finding.

## What already gates missing outputs on master

`ResultsCollector` (`pulsar/client/staging/down.py`) only attempts outputs Pulsar's listing contains:

- Regular outputs: `__collect_outputs` attempts only if `pulsar_outputs.has_output_file()` (basename in `output_directory_contents`).
- `from_work_dir` outputs: since #594, a name missing from `working_directory_contents` is skipped (`continue`).
- Metadata, job-dir and other work-dir files are listing-driven.

So on current master an output the tool never wrote never reaches the backoff executor through `ResultsCollector`. The one remaining production backoff case is *listed then gone*. `test_missing_regular_output_still_fails_collection` calls `collect_output` directly, bypassing the listing gate. The production incidents (0.16.3) predate #594.

## What the PR adds on top

1. A per-output `os.path.exists` precheck plus NFS revalidation in `PulsarServerOutputCollector` (duplicates the listing as an existence check).
2. `d3a0f9be`: un-skips unlisted exact `from_work_dir` names so (1) has something to wait for. This change causes P2 1 and P3 1 and reaches Galaxy-side collection.
3. A per-directory memo, the non-zero-exit skip, and a new manager option.

Sibling inconsistency: an unlisted exact `from_work_dir` name gets the NFS wait, but an unlisted regular output doesn't (still gated by `has_output_file`, as the PR body says). Both come from the same NFS-lagged listing.

## Alternative: re-list for missing exact `from_work_dir` names, not a per-output precheck

In `post.__collect_outputs`, before building `PulsarOutputs`:

- Compute exact (non-glob) `work_dir_outputs` names missing from `working_directory_contents`.
- If any are missing and the tool didn't record a non-zero exit, sleep, `listdir`, and re-list, up to `output_collection_retries` times, stopping once none are missing.
- Make `FileNotFoundError` non-retryable in the postprocess `should_retry` for the listed-then-gone race.

Regular outputs are left out deliberately. Including them would make a successful tool that legitimately leaves a regular output unwritten pay retries × 2 s, which master and the PR both avoid. That would also break the #329 review ask (b): no extra runtime for successful jobs. That keeps today's split, where only `from_work_dir` names get NFS tolerance.

Gains:

- One place for NFS tolerance, at the seam that already decides what gets attempted.
- No per-directory memo: re-listing is already per directory.
- No per-output stat.
- `ResultsCollector` and Galaxy-side collection stay as #594 left them, so `d3a0f9be` goes away, and with it P2 1, P3 1 and the review branch's `missing_sources` fix.
- `retry_missing_source` can still move to util (first commit) or stay put.

Losses:

- Listed-then-gone via rsync/scp (`CalledProcessError`) still gets backoff. That race is rare.
- Galaxy-side copy/hardlink of NFS-lagged unlisted names stays unhandled, as on master. That isn't #298's scope.
- Less transport-agnostic than a precheck, but the listing is already the authority for which outputs get attempted.

## Verdict

The PR's layer (server collector, before the executor) is defensible. mvdbeek added `d3a0f9be` after merging #594, so un-skipping unlisted exact names was deliberate. Still, a listing-level re-list for exact `from_work_dir` names looks smaller and avoids P2 1 and P3 1. Raise it as a question ("was this considered?"), not a blocker. If the author adopts it, the review branch's `40fee8bd` becomes moot.
