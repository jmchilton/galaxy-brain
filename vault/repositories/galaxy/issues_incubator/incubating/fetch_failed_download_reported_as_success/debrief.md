# Debrief: failed downloads reported as success

## Result

The three findings are real, on every supported release and on `dev`, and they are one issue. Findings 4 and 24 are forms that read the fetch job's `ok` as "the import worked". Finding 39 is the reason that this is wrong, and the trap is the same for API clients. The data landing page, which no finding mentions, does the same.

Checked on 2027-01-01:

| What | How | Where |
| --- | --- | --- |
| The job is `ok`, with empty stderr and no job messages, for a collection, for datasets and for two collections of which one is good | API test, [reproduce_job_states.py](reproduce_job_states.py) | `release_25.1` (`a8120bf2f91`) and `dev` (`83f14d24a3d`), same results |
| Landing page, sample sheet wizard and rule builder report success and never request the collection | Component tests, [reproduce_client.patch](reproduce_client.patch) | `dev` |
| Rule-based Data Import and the sample sheet form | The guides' browser runs, see [raw.md](raw.md) | 26.2.rc1 |
| The client code checks only the job there too | Read, not run | 25.1 to 26.2 |

## Duplicates

Nothing covers it. Nearby: [#23519](https://github.com/galaxyproject/galaxy/issues/23519) and [#23636](https://github.com/galaxyproject/galaxy/pull/23636) (the same mistake in tool tests, fixed by checking the dataset), [#23642](https://github.com/galaxyproject/galaxy/issues/23642) (structured failure records, open), [#25258](https://github.com/galaxyproject/galaxy/pull/25258) (drops a sheet from the form when the job fails). [#8488](https://github.com/galaxyproject/galaxy/issues/8488) is the opposite bug: one bad link failed every dataset. [#11276](https://github.com/galaxyproject/galaxy/pull/11276) fixed it, and the job has been `ok` in such cases since.

## Is finding 39 intended?

Yes. #23519 and #23642 describe an `ok` fetch job with one failed dataset without calling the state wrong, and `test_tool_test_reports_failed_upload` asserts it. One job can import several things, so no single job state fits a request that worked in part. The reason is in the API already, on the collection or the dataset. What is missing for scripts and agents is that the documentation of `POST /api/tools/fetch` tells them to look there.

## Does it depend on finding 32?

No. A failed download already marks the collection as `failed`, and that is all this fix needs. The branch `collection_bad_checksum_25_1` doesn't touch `fetch.ts`, `FetchLanding.vue`, `SampleSheetWizard.vue` or `RuleCollectionBuilder.vue`. The two add up: once a wrong checksum fails the collection, the forms report that too.

## Oldest release

25.1, the oldest supported one. `fetch.ts`, the landing page and the sample sheet wizard are new in 25.1. The rule builder's `waitOnJob` is the same in 25.0.

## Choices for the implementer

- **When some items worked and some failed.** Rule-based Data Import can make several datasets or collections in one job. One plain "failed" would make people import the good ones again.
- **How to get the states.** Request each item named in the fetch response, or follow the history as the upload panel does in 26.2. `uploadDatasetMonitorStore.ts` isn't in 25.1 to 26.1.
- **The sample sheet grid after a failure.** From the source, not tried: the grid is taken away during the import and comes back with its first values, so what people typed into the columns would be lost. That happens today when the job fails, but this fix would show it more often.

## Left out

- **An archive that is imported as separate datasets and can't be downloaded.** The job is `ok`, the response names nothing, and the history stays empty, so the reason is lost (API test on `dev`; the last test in `reproduce_job_states.py`). This is worse than the cases in the issue, but there is no item that a form could check, so the server has to change first. It's worth its own issue.
- Changing the job's state, or listing the failures in `job_messages`. The proposal says why.
- One failed file loses all the others in a collection. That is a deliberate default, with `allow_failed_collections` as the other choice for API users.
- A collection sent without a name is named neither in the fetch response nor in the job's outputs, so an API client has to search the history for it. The rule builder and the sample sheet form always send one, but a data landing request may not, so the proposal mentions it for the landing page.
- When Galaxy refuses the fetch request itself, `fetchDatasetsToResponse` in `client/src/api/tools.ts` drops the error, and the forms can only show "Cannot read properties of undefined (reading 'jobs')". Seen in a component test on `dev`. It's a separate small bug in the same code, so the same branch could fix it.
- Trying a failed download again.

## Review

A fresh subagent checked the proposal against the code, the logs and the cited issues and PRs, and found no duplicate and no wrong premise. It narrowed the claims about versions and about #23636, added #8488 and #11276 as the reason to keep the job `ok`, and found that the fetch response doesn't name everything a data landing imports. It also found the archive case from the source. That was then reproduced, and moved out of this issue.
