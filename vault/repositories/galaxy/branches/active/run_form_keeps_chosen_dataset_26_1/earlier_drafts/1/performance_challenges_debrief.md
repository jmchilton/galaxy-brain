Run via Claude Opus 5.6.

# Performance challenges debrief

One real problem, in the client, is fixed. The extra request is cheap in the usual case of one or a few chosen items.

## Fixed: freezes with many chosen datasets

The form now keeps every chosen item on each reload, so loops over the selection run again at every history change. Before the branch, a reload cut the selection down to the first page. `FormSelect` was roughly cubic and `FormData` quadratic in the number of chosen items.

Time for one reload of the options in Vitest (jsdom, one run each, on a busy machine):

| Chosen datasets | Simple select, before | after | Column select, before | after |
| --- | --- | --- | --- | --- |
| 100 | 73 ms | 46 ms | 21 ms | 13 ms |
| 500 | 2.2 s | 150 ms | 167 ms | 65 ms |
| 1000 | 15.9 s | 466 ms | 599 ms | 163 ms |
| 2000 | not run | not run | 2.5 s | 756 ms |

The column select itself was stubbed, so those numbers cover `FormData` only. Opening the form with 1000 datasets went from 15.9 s to 1.5 s (simple) and from 662 to 342 ms (column).

- Fix: `99c19f723e0`, a fixup of `6828e2954b1`. Lookups go through maps and sets.
- Its test counts how often item ids are read for 7 and 14 datasets: 2.1 times as many with the fix, 3.2 times without.
- All 300 tests in `components/Form` and `components/Workflow/Run` pass, eslint and prettier too. `vue-tsc` wasn't run, because the machine was reserved.

`FormSelect` is used by other forms as well; its behaviour should be the same.

## The extra request

**How often.** Only when a chosen item is missing from the new options. Then it is one request per 100 items for the workflow inputs, at each history change. The history is polled every 3 s in an active tab, and only changes reload the form. In the expanded form, each tool step with such an item sends its own. Each reload already downloads the whole run form, and already rebuilds each tool step.

1000 chosen datasets send 10 requests at once. That is the only case in which a rate limiter could matter. Processing the answers takes about 20 ms.

**URL length.** Calculated for 100 items: 2.8 to 3.9 kB with 16-character ids, 4.4 to 5.5 kB with 32-character ids. That is below nginx's default of 8 kB. 200 items per request wouldn't be safe.

**Queries.** Measured with the real manager on in-memory SQLite, one history with 100,000 datasets and 100 lists of 1000:

| Request | Time | Queries |
| --- | --- | --- |
| 1 dataset by `type_id-in` | 17 ms | 2 |
| 100 datasets by `type_id-in` | 39 ms | 2 |
| 100 datasets by primary key (not implemented) | 7 ms | 2 |
| 100 newest visible items, like a history panel page | 177 ms | 3 |
| 100 lists of 1000, with their summaries | 1.3 s | 103 |

- `type_id` is a computed string, so no index helps and the server reads all items of the history. It does that for each request.
- Collections cost one more query each, which reads all their elements. `elements_states` and `elements_datatypes` come from that query. The history panel pays the same for the collections it lists. A single large list is about 13 ms here.
- Not measured: Postgres, HTTP, serialization and response size. They need a server.

**Narrower request.** Not possible now. This endpoint always adds `keys` to the summary view, and the other shared view, `detailed`, is larger.

## Proposed, not implemented

1. Let the server filter `type_id-in` by primary key per type. It is a small change in `HistoryContentsFilters` that also helps the data dialog, but it is a server change in a client fix. Check the plan on Postgres first.
2. Skip the lookup of a load when a newer one has started. It saves requests when the history changes quickly.
3. Longer term, send the chosen items with the run form request and let the server return them as `pinned`, as it does for tool forms. That removes the extra request.
