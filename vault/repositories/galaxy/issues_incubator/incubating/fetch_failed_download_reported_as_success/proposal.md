# Import forms report success when a download failed

Three import forms show a green success message after a download failed, because they only check the fetch job, and that job is `ok` even when its downloads fail.

One of the four links in this sample sheet answered 504. The workflow form says the sheet was created and keeps it as a valid input. The history shows it failed, with 0 datasets:

![The workflow form says "Sample sheet collection successfully created!" beside a red, empty collection in the history](https://raw.githubusercontent.com/jmchilton/galaxy-field-guides/f08ce4fc7b2cfa9a0d87f36f4460074d17328e97/runs/sample-sheet-rnaseq/2026-12-27-explore-7/failed-sheet.png)

| Form | What it says after the failed download |
| --- | --- |
| Sample sheet in a workflow form | ✅ "Sample sheet collection successfully created!" |
| **Rule-based Data Import** | ✅ "Data imported and should be available in your history." |
| Data landing page | ✅ "Data imported successfully." |

The reason, such as "504 Server Error: Gateway Timeout", is only found by opening the red item in the history.

**To reproduce**, open a workflow with a sample sheet input, click **Create**, choose **Pasted Table**, paste a few links with `https://httpbin.org/status/504` among them, and click **Import**.

An API client that waits for the job is misled in the same way. This is what `POST /api/tools/fetch` leads to when one of two downloads fails:

| Request | Job | Where the failure shows |
| --- | --- | --- |
| One collection | `ok`, empty `stderr` | The collection: `populated_state` is `failed`, `populated_state_message` has the reason |
| Two datasets | `ok`, empty `stderr` | The dataset: `state` is `error`, `misc_info` has the reason |
| Two collections, one of them good | `ok`, empty `stderr` | The bad collection; the good one is imported |

The job state makes sense: one job can import several things, and some of them worked. But nothing in the API documentation says that `ok` doesn't cover the downloads.

<details><summary>Why it happens</summary>

- `useFetchJobMonitor` in `client/src/composables/fetch.ts` sets `fetchComplete` when the job ends without an error state. The sample sheet wizard and the landing page use it.
- `waitOnJob` in `RuleCollectionBuilder.vue` does the same with its own polling, and `RulesStandalone.vue` then shows the message.
- None of them looks at the collections or datasets that the job made.

</details>

<details><summary>What was checked, and on which version</summary>

- The API table: an API test on `release_25.1` (`a8120bf2f91`) and `dev` (`83f14d24a3d`), with a local server that answers 504. Same results on both. The archive case in the details below was run on `dev` only.
- The forms, in the browser on 26.2.rc1: the sample sheet form and **Rule-based Data Import**.
- The forms on `dev`: component tests with an `ok` job and a failed collection. The sample sheet wizard and the landing page show the success message, and the rule builder reports success. None of them asks for the collection.
- In 25.1 to 26.2 the client code also checks only the job (read, not run). The landing page wasn't tried in a browser.

</details>

## Context

Related to 🎯 #23519, where tool tests took a fetch job's `ok` for a successful upload; 🔀 #23636 fixed that by reporting the dataset's error when the test then fails, and kept the job `ok`. Related to 🎯 #23642, which proposes structured records for failed downloads. A follow-up to 🔀 #25258, which drops a sample sheet from the workflow form when its import fails, but only if the job fails.

## Proposed Approach

Let the forms check what was imported, not only the job, and show the reason when something failed. Keep the job `ok`, and document that API clients have to check the imported items.

<details><summary>Details</summary>

- When the job is done, have `useFetchJobMonitor` load the datasets and collections named in the fetch response. Report success only if none of them failed, and otherwise give the name and the reason of each one that did. Before 26.2 the monitor doesn't keep the response.
- The response doesn't name a collection that was sent without a name, or the datasets of an archive (`elements_from`). A data landing request can contain both, so look for those in the history.
- Not covered here: when an archive to import as separate datasets can't be downloaded, the job is `ok` and nothing appears in the history, so there is no item to check. That needs a change on the server (`collect_dynamic_outputs` ignores `error_message` for `hdas`) and its own issue.
- Use the same monitor in `RuleCollectionBuilder.vue` instead of its own polling.
- When only some of several items failed, say so, so that nobody imports the good ones again.
- Since 26.2 the sample sheet wizard takes a failed sheet out of the workflow input through `failed-collection`. It only has to hear of the failure.
- After a failure the wizard builds its grid again from the first values (from the source, not tried). Keep what people typed into it.
- The upload panel in 26.2 already works like this: `uploadDatasetMonitorStore.ts` follows the datasets and collections themselves.
- In the description of `POST /api/tools/fetch`, say that an `ok` job doesn't mean that every download worked, and name the fields to check. With `allow_failed_collections`, the collection is `ok` too, and only its datasets show the failure (on `dev`, since #25490).

</details>

## Alternative Approaches

Ending the job in `error` would reach every client at once, but one bad link would then also fail the datasets and collections that were imported correctly.

<details><summary>Alternatives In Detail</summary>

### Alternative: End the fetch job in `error` when a download fails

<details><summary>Description</summary>

#### Details

Scripts and agents that only look at the job would notice the failure without a change.

#### Why the proposed approach is preferred

When a job ends in `error`, Galaxy sets all of its output datasets to `error`, including the good ones (`finish` in `lib/galaxy/jobs/__init__.py`). One bad link failing every dataset was reported as a bug in #8488 and fixed in #11276. The `ok` job beside a dataset in error is also tested, in `test_tool_test_reports_failed_upload`.

</details>

### Alternative: Keep the job `ok` and list the failed downloads in its `job_messages`

<details><summary>Description</summary>

#### Details

A client that only reads the job would find the reasons there.

#### Why the proposed approach is preferred

It could be added later, but a client still has to know to look there, and the collection and the dataset already hold the reason. How to record such failures in a structured way is the subject of #23642.

</details>

</details>
