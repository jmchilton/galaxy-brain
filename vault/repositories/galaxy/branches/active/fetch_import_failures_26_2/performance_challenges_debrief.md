Run via Opus 5.6 at inherited effort.

# Performance challenges debrief, third round

Nothing is worth changing, so there is no commit. At `cde60edca14`, a lasting proxy error such as 522 costs at most three extra requests per item, as a 503 already did, and the waits between them hold.

The requests after an import, the polling and the grid's editing were measured in the [first](earlier_drafts/1/performance_challenges_debrief.md) and [second round](earlier_drafts/2/performance_challenges_debrief.md). `fetchImports.ts` hasn't changed since the second, so those weren't measured again.

## 1. Retries after 408 and all 5xx (`isRetryableApiError`)

New are 408, 501, 505 and above, which includes the 52x codes of Cloudflare. 429, 500, 502, 503 and 504 were retried before.

Measured with the real stores and API client and a mocked server that always fails, in real time. A 404 isn't retried, so it shows what a 522 cost before.

| Case | Requests | Per item | Last one after | Waits before the 1st, 2nd, 3rd retry |
|---|---|---|---|---|
| 200 datasets, 404 | 200 | 1 | 3 s | none |
| 200 datasets, 503 | 800 | 4 | 26 s | 3 to 9 s, 3 to 12 s, 4 to 9 s |
| 200 datasets, 522 | 800 | 4 | 26 s | 3 to 9 s, 3 to 9 s, 4 to 9 s |
| 20 datasets, 522 | 80 | 4 | 13 s | 1.1 to 1.9 s, 2.0 to 3.7 s, 4.3 to 7.9 s |
| 25 histories, 522 | 100 | 4 | 13 s | 1.0 to 2.0 s, 2.0 to 4.0 s, 4.1 to 7.4 s |
| 40 polled jobs, 404 | 40 | 1 | at once | none |
| 40 polled jobs, 522 | 160 | 4 | 4 s | 1 s, 1 to 2 s, 1 s |
| 1 import, 522 | 11 in 30 s | no limit | until it is gone | 3 s each |

- **Datasets and histories** wait longer each time, with a random part. Reading a dataset again after the last retry sent nothing.
- **Many items at once:** the API client sends at most 100 requests per 3 s, which is why the waits with 200 datasets are longer. During those 26 s, other requests of the page can have to wait for their turn too. That is the same with a 503.
- **Polled jobs** don't wait longer each time and ignore `Retry-After`. They retry after about 1 s, three times, and then stop. The job store did this before for 503. In return, one 522 no longer ends the poll of a running job.
- **An import** asks every 3 s, as often as while it runs, and the next request only starts after the last one was answered. It stops when the form is closed.
- **Errors that never pass:** Galaxy uses 501 for things that aren't configured or implemented. By reading, none of the requests behind these stores can get it from Galaxy.

Speculative: after a 524, Galaxy may still be working on the request that the proxy gave up on, so retries could add up to three more slow requests per item. 504 has the same problem and was retried before.

## 2. Rule builder's `importing` event

By reading: it is sent twice per import, at the start and at the end, not at each poll. It only changes the wizard's buttons, and adds no requests.

## 3. Sample sheet: trimming and `missingLinksMessage`

By reading: trimming is one pass when the rows are built, and the check is one pass per required link column when **Import** is clicked. Neither runs while editing, and neither compares rows with each other. The link column of the landing page's grid only does work when a link is edited.

## What ran

One script outside the repository with eight cases, all passed. The worktree wasn't changed.

## Not checked

- A real server, proxy or browser. Some browsers repeat a request after a 408 themselves, which would come on top.
- The time of trimming and of the check with a large sheet.
- The other stores that use the same cache (collections, invocations, job parameters). They share the code that was measured with datasets.
- The repository's own tests, as nothing changed.
