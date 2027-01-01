Run via Opus 5.6 at inherited effort.

# Performance challenges debrief, second round

Nothing was worth changing, so there is no commit. HEAD (`87aa4f67978`) sends the requests that the [first round](../1/performance_challenges_debrief.md) measured on PostgreSQL, and editing the sample sheet stays fast with 10,000 rows.

Everything below ran in scripts outside the repository, with mocked responses. No Galaxy server or database was started.

## 1. Requests after an import (`fetchImports.ts`)

The measured version (`233da936a7a`) and HEAD ran on the same 1,500 random imports: lists, folders, archives, named and unnamed collections, and datasets of other jobs.

- **Results:** the same failures and the same `partial` in all of them. 848 had failures, 740 were partial.
- **Requests:** the same filters, keys and pages, at most three per import.
- **One difference:** the requests for datasets and for collections are now sent together, not one after the other. In one import they arrived in the other order.

No Python file under `webapps`, `managers` or `model` changed since the measurement, so the old timings weren't repeated.

## 2. Polling (`fetch.ts`)

Counted for an import of one dataset, with the tab made visible ten times in the 30 s after the end:

| Case | Job requests | History requests | Ends after |
|---|---|---|---|
| Job done at the 4th look | 4 | 1 | 9 s |
| Check fails five times (500) | 1 | 6 | 15 s |
| Check refused (403) | 1 | 1 | at once, as failed |
| Job request fails six times (500) | 7 | 1 | 18 s |

- After the end there were no more requests and no timers left.
- A repeated check doesn't read the job again. That matters, as the job of a large import is the biggest response (3.9 MB for 10,000 listed datasets).
- A refused check now ends the import. In the first round it was repeated every 3 s without an end.
- Server errors are still repeated every 3 s without an end, and the forms say so.
- After a 429, the API client itself waits and repeats the request.

The script's run for this table is marked as failed: its last case, the 429, makes the API client log a warning, and the test setup doesn't allow that. The numbers were printed before.

## 3. Editing the sample sheet

The real grid (ag-grid 31.3.4) in happy-dom, a simple sheet with four columns, four edits per column. Times are blocked time on a busy machine, without real layout or painting.

| Rows | Opening the sheet | First edit of a link | Later edits of a link | Building the request |
|---|---|---|---|---|
| 100 | 0.5 s | 84 ms | 5 to 11 ms | 1 ms |
| 1,000 | 0.3 s | 16 ms | 3 to 5 ms | 4 ms |
| 10,000 | 0.7 s | 32 ms | 7 to 10 ms | 33 ms |

The 84 ms for 100 rows is probably warm-up, as it was the first edit of that run; another run had 14 ms.

- **What an edit recomputes:** the grid hands back a new array of all rows, 20 ms after the last edit. That is older than this branch. The column definitions stay the same object, and the grid keeps its rows.
- **Links are cheaper than identifiers.** An identifier is compared with all others (4 to 5 ms with 10,000 rows); a link isn't.
- **The sheet stays in the page while importing.** By reading: a poll doesn't change its props, so it isn't rendered again. The grid only draws the visible rows.
- **The spreadsheet download** now takes its rows from the sheet. That is one pass per click.

## Not changed, older than this branch

- Each poll of the job returns the whole request and all outputs. No job endpoint is meant for reading only the state (`console_output` has it, next to the output). One would help all users of the job store, but is a server change.
- The server's N+1 queries for `creating_job` and for collections, as described in the first round.

## Not checked

- A real browser with a large sheet, and the paired types with a large sheet.
- PostgreSQL again.
- Whether anyone imports 10,000 items with these forms.
- The repository's own tests weren't run, as nothing changed.
