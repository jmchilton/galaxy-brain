Run via Opus 5.6 at inherited effort.

# Performance challenges debrief

The check after an import was slow for large imports: 13 to 25 s for 10,000 datasets, because Galaxy runs one or two queries per dataset for `creating_job`. It now asks for the failed datasets only, and takes less than 0.5 s unless thousands failed.

Commit: `233da936a7a`, on top of `3f479240fa8`.

## Setup

- PostgreSQL 16 in a temporary container (500 MB), with a Galaxy of this worktree in one process. Requests went through its real API as a normal user.
- 300 filler histories of 1,000 datasets, one history with 100,000 datasets and 5,000 collections, and imports of 1,000 and 10,000 datasets. 1% of each import failed, unless noted.
- The rows were written by a script; no data was really imported. Times are the best of two to five on a busy machine (one run for the 24 and 25 s ones). Query counts include about 6 fixed ones and a few from Galaxy's own background threads.

## 1. What the check cost

| Import | Before: size, time, queries | Now: size, time, queries |
|---|---|---|
| 1,000 listed | 601 KB, 1.2 s, about 1,000 | 6.5 KB, 0.03 s, 10 |
| 10,000 listed | 6.0 MB, 13 s, about 10,000 | 65 KB, 0.09 s, 10 |
| Archive of 1,000 | 588 KB, 2.3 s, about 2,000 | 34 KB, 0.2 s, 140 (two requests) |
| Archive of 10,000 | 5.9 MB, 25 s, about 20,000 | 94 KB, 0.4 s, 325 (two requests) |
| Archive of 10,000, no failure | not measured, the same work as the row above | 0 KB, 0.04 s, 6 |
| 10,000 listed, all failed | not measured | 6.5 MB, 3.6 s, 26 |
| 10,000 in an archive or folders, all failed | not measured | 6.7 MB, 24 s, about 20,000 |

Sizes are uncompressed; gzip makes the large ones about 18 times smaller.

- **`creating_job`** is the N+1: one query per dataset, and a second one if no job is linked, to look for the dataset it was copied from.
- **`misc_info` and the summary view** aren't: 10,000 datasets without `creating_job` take 3.4 s and about 25 queries.
- **Collections** have an N+1 too: 1,000 collections take 1.9 s, 1,000 queries and 910 KB. Left alone, as a request rarely has that many.

## 2. What changed

In `client/src/api/fetchImports.ts`:

- **Failed datasets first** (`state-eq=error`). If nothing failed, that is the only request for datasets.
- **No `creating_job` for plain lists.** The fetch response names those datasets, so their ids tell whose they are. It is still requested for folders and archives.
- **`partial` from the response:** a listed dataset that didn't fail was imported. Placeholders of folders and archives don't count.
- **Folders and archives:** only if something failed and nothing else is known to be imported, it asks for datasets that are `ok`, `deferred` or `failed_metadata`, 50 at a time, until one has no job. Placeholders have a job. One page is normally enough. A single limited request could miss the data if another job added many datasets first.

`state-eq=failed` and `state-in=error,failed` are refused with a 400, also for collections. So collections are still requested without a state filter.

## 3. The bounds in a large history

History of 105,000 items with 5 new ones, on PostgreSQL:

- **`hid-ge`:** index scan on `history_id`, then a filter that removes 100,000 rows. 47 ms.
- **`create_time-ge`:** the same scan, 59 ms. The plan also read the whole `dataset` table, as it expected 9,000 rows instead of 5. The test data has many rows with that same time, so a real server probably plans better.
- **Whole request:** 0.06 to 0.09 s with either bound.

There is no index on `(history_id, hid)`, so the cost grows with the history. At this size it doesn't need one.

## 4. Polling

By reading, and by the existing unit tests:

- The job is polled every 3 s (10 s in a background tab) and stops when it ends. The check then runs once and stops. Returning to the tab starts neither again. All three forms share this code.
- The rule builder polled every second before this branch.
- A check or a job request that fails is repeated every 3 s without an end, also for errors that won't go away, such as a deleted history. Not changed: the forms say that they try again, and the request is cheap now.

**Not changed, older than this branch:** each poll of the job returns the whole request and all outputs. That is 392 KB and 0.08 s for 1,000 listed datasets, and 3.9 MB and 0.6 s for 10,000. `full=false` saves nothing. A light request for the state would help every user of `useJobWatcher`.

## Tests

- **Unit tests:** a new one for an archive's data among 60 datasets of another job. The one for plain lists now checks that there is a single request, with the filter and without `creating_job`. The mock supports the state filters and pages.
- **API test:** also checks both state filters against a real server.

## Results

- **Vitest:** FetchLanding, RuleCollectionBuilder and SampleSheetWizard pass (31 tests).
- **API test** `test_fetch_reports_failed_downloads_on_items`: passes.
- **Playwright:** all four tests in `test_data_landing.py` pass.
- `vue-tsc`, eslint, ruff and black: no errors.
- The browser tests of the rule builder and the sample sheet weren't run again, though they use the changed code.

## Speculative or not checked

- That imports of 10,000 datasets happen in these forms.
- Whether a proxy would have cut off the old 25 s request. It would then have been repeated every 3 s.
- A much larger database, or one under load.
- The case with everything in a large archive or folder failed is still slow (24 s, once). Loading the jobs together in the contents API would fix it, and the same N+1 for other clients. That is a server change outside this branch.

The container and its data are removed.
