# Performance challenge: galaxy#25258

Claude Opus 5.5, medium effort, commit c44f6e8617d. Findings are in [performance_challenges_review.md](performance_challenges_review.md).

## Suggestion

- Dispose the job watcher on unmount (P2 1). Measured with vitest; the fix was tested on a temporary copy of `fetch.ts`.

## Checked by reading the code, no finding

- **Requests while mounted:** still one job poll every 3 seconds. Selecting early adds no polling loop.
- **Early-selected collection:** `FormDataSampleSheetSummary` fetches collection details once, then again whenever the history poll reports the HDCA changed. It did this for any selected sample sheet already, and there is little to return while the collection is unpopulated.
- **Workflow scheduling:** an unpopulated collection is recorded as a tracked `DATASET_COLLECTION` dependency, so the scheduler checks it with batched queries instead of re-evaluating the invocation each cycle.
- **Fetch response:** `/api/tools/fetch` already returned `output_collections`; the client now keeps it.

## Noted, pre-existing

- The mounted poll asks for the full job every 3 seconds, though it needs only the state until the job fails.

## Measurement plan

To confirm P2 1 in a browser: import a slow URL from the run form, submit, and watch the network panel for `/api/jobs/{id}` requests during and after the import. Not run here, since Galaxy wasn't to be started. `request_json` response sizes were not measured.
