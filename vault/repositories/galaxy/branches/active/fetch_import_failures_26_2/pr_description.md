Fix the import forms saying "successfully created!" when a download failed - the sample sheet, rule-based import and data landing forms now say what failed and why.

| Before: one of four links answered 504 | After: one of two links answered 404 |
| --- | --- |
| ![The workflow form says "Sample sheet collection successfully created!" and selects the sheet, which is red and empty in the history](screenshots/BEFORE_sample_sheet_download_failed_26.2.rc1.png) | ![The workflow form shows Galaxy's reason with the link that failed, keeps the sheet, and the input is empty and required again](screenshots/workflow_run_sample_sheet_download_failed.png) |

In the picture on the left, the workflow input has a green tick and holds a failed collection with 0 datasets. The reason is only in the history, behind the red item.

All three forms watch the fetch job, and that job ends `ok` even if its downloads fail. One job can import several things, so this makes sense, but it doesn't mean that the data arrived. The forms now also check the datasets and collections that the job made.

***The fetch job still ends `ok`, and API requests and responses keep their shape. Scripts that only look at the job aren't helped by this, but the description of `POST /api/tools/fetch` now tells them what else to check.***

***Only these three forms change, not the Upload panel. Two kinds of failed downloads still look like a success in them: archives of separate datasets, and imports into a data library ([details](#not-covered)).***

## What people see now

| Form | Before, after a failed download | Now |
| --- | --- | --- |
| Sample sheet in a workflow form | ✅ "Sample sheet collection successfully created!" | ❌ The reason, with the links that failed. The failed sheet is taken out of the input, and what was typed is still in the grid |
| Rule-based Data Import | ✅ "Data imported and should be available in your history." | ❌ What failed and why, up to ten items by name, and a way back to the rules |
| Data landing page | ✅ "Data imported successfully." | ❌ What failed and why, up to ten items by name. If nothing was imported, the table stays, and datasets in it can be corrected |

- **One bad link still fails the whole sheet or list,** as before. Galaxy keeps none of its datasets, so importing again downloads all of them.
- **Some of it worked.** With separate datasets or several collections, the rule builder and the landing page then say that the rest is in the history. The landing page doesn't offer the same import again, as that would duplicate the good data. The rule builder asks to leave out what was imported.
- **Broken links can be corrected in the sample sheet** and imported again. They were read-only, so correcting one meant starting the sheet over. A row that lacks a link is named; before, **Import** did nothing.
- **A value in a cell that is still open** is imported too.

<details><summary>Pictures of the other two forms, and of a corrected link</summary>

Data landing page, two of four items failed:

![The landing page lists two failed datasets with the reason, and says that the rest is in the history](screenshots/data_landing_failed_download.png)

Rule builder, one of two failed:

![The rule builder lists the failed dataset with the reason](screenshots/rules_failed_download.png)

A corrected link in the sample sheet, before importing again:

![The link of the second sample is being edited below the message of the failed import](screenshots/workflow_run_sample_sheet_link_corrected.png)

</details>

## Changes outside the three forms

- ***Retries reach further than the import forms: the stores for histories, jobs, datasets, collections and most other single items now also retry after a 408 and every 5xx code.*** They did this for 429, 500, 502, 503 and 504 before. It's still at most three times.
- **One change on the server:** a failed dataset that only the running job creates, such as one in a folder, is now stored with a size of 0. It had none. Normal servers accept that, but the strict check that CI turns on refuses it, and the job then never finishes.
- **Two fixes in the workflow form:** a required input stays empty after its import failed, where it fell back to another collection. And the sample sheet survives a failed refresh of the history.

## Not covered

- An archive of separate datasets that can't be downloaded leaves nothing in the history, so the forms still report success. That needs a change on the server.
- A data landing request can also import into a data library. The forms only check the history, so a failed download there still counts as a success (read, not tried).
- Collections on the landing page can't be corrected after a failure: 26.2 refuses them once they were edited. #25489 fixed that on `dev`.
- Rows of a sample sheet with the same identifier, or none, still replace each other without a message. All of their downloads work, so that is another bug.

<details><summary>How the failures are found</summary>

- `useFetchJobMonitor` in `client/src/composables/fetch.ts` follows an import as one state: waiting, imported or failed. The rule builder had its own polling and now uses it too.
- When the job is done, `client/src/api/fetchImports.ts` asks the history for failed datasets, for collections, or for both, limited to what was added since the import. That is one or two requests. Only after a failure with folders or archives are there more. Checking an import of 10,000 datasets, 1% of them failed, took 0.09 to 0.4 s on PostgreSQL. If all of them failed, it took 3.6 s, and 24 s for an archive or folders.
- Galaxy doesn't link every dataset to the job that made it. Those in folders and archives, and collections without a name, aren't. They count if the request can lead to them. Two such imports at the same time can therefore show each other's failures. The other choice was to miss failures.
- If the check itself fails, the forms say so and try again. If Galaxy refuses for good, for instance after a logout, they say to look in the history, and the workflow input keeps the sheet.

</details>

<details><summary>Reading it by commit</summary>

| Commits | What |
| --- | --- |
| `38d4b7f0f43` | Tests that pass before the fix |
| `4d7eb18db74`, `71e21acac49`, `2da241a7473` | Refactoring: browser tests, one state for an import, the first columns of a sheet |
| `892fed51032`, `ba0983b6d9b`, `397ac0e0b1f`, `79f4c1ccd77` | Small fixes: retries, open cells, the workflow form |
| `e3e3182e181` | The API description |
| `32bd039acf8`, `3d59c703a46` | **The fix,** in the sample sheet and landing forms, then in the rule builder |
| `4b0bbc30dd6`, `7011868b287` | Links that can be corrected, and rows that lack one |
| `188ff10e03a` | The size of failed datasets. It comes late because CI found it late; under CI's strict check the API test of the first commit needs it |
| `35ec9a1e1d6`, `0249790feab`, `e85cfeab9c8` | Corrections from the last read-through: imports that can't be checked aren't called failed, unit tests, and the API description |

About 60% of the added lines are tests.

</details>

## Merge Forward Advice

This will conflict with `dev` in 9 files, where Bootstrap components, `FormData` and the rule builder's grid were changed. Keep `dev`'s components and this branch's states and messages.

One thing won't show up as a conflict. If Galaxy starts to add a red dataset for an archive that can't be downloaded, as the branch `collection_bad_checksum_25_1` does, the line about archives in `FETCH_DESCRIPTION` becomes wrong.

## Risks

Risks are minimal - the messages, the retries and the size can all be changed again later (a two-way door).

<details><summary>Risk Details</summary>

- Import forms can show a failure that belongs to another import, if two with folders, archives or unnamed collections run at the same time in one history.
- After a lasting 408, 501 or 52x, each item costs up to three more requests, as it does after a 503. The forms ask every 3 s until the import can be checked or the form is closed.
- The API description says where failures show up, so clients may start to rely on it. It describes what Galaxy does today, and an API test checks the cases that the forms rely on.
- It is a large change for a release branch.

</details>

<details><summary>Risk Review Advice</summary>

Look most closely at `fetchImports.ts`. It decides which items of a history belong to an import, and a mistake there gives a wrong message in all three forms.

The change in `simple-error.ts` is two lines, but every store that uses the retries gets it.

</details>

## Context

Follow-up to 🔀 #25258, which takes a sample sheet out of the workflow form if its import fails, but only if the job fails. Related to 🎯 #23519 and 🔀 #23636, where tool tests took the `ok` of a fetch job for a successful upload, and to 🎯 #23642 about structured records of failed downloads. Alternatives kept on 🌿[fetch_import_failures_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2_alt_original_scope) - the links in the sample sheet can't be edited - and 🌿[fetch_import_failures_26_2_alt_expansion_1](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2_alt_expansion_1) - rows that lack a link aren't named. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep as implemented, after two expansions: links in the sheet can be corrected, and rows that lack one are named.</summary>

The third evaluation found only small leftovers, and one bug that should get its own issue: rows of a sample sheet with the same identifier or none replace each other. It also lists ways to split the branch. The cleanest is three PRs: the small fixes, the reports, and the corrections in the sheet.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/scope_evaluation/). Run via Opus 5.6 at inherited effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The structure holds; the third round changed one name that had two meanings.</summary>

`partial` also stood for "can't be checked". In the forms it is now `mayHaveData`, which is what decides whether importing again could duplicate data. No file passes 1,000 lines because of the branch.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/thermo_nuclear_review/). Run via Opus 5.6 at inherited effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>A more realistic test found a link with only spaces that wasn't noticed, and one test passed without the code it tests.</summary>

Both are fixed. The changed tests were run without the code they test, and fail at their own assertions.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/test_challenges_debrief/). Run via Opus 5.6 at inherited effort.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>The new retries cost at most three more requests per item, as a 503 did before.</summary>

Measured with the real stores and a mocked server that always fails. The requests after an import were measured in the earlier rounds. No real proxy was tried.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/performance_challenges_debrief/). Run via Opus 5.6 at inherited effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Seven findings: three fixed, four left with reasons.</summary>

Fixed: the landing page offered to import again when it couldn't tell what became of the import, the rule wizard's workbook shortcut still worked during an import, and one warning wasn't shown. It read the code and ran no tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests and three refactorings come before the fixes and the feature.</summary>

Later corrections were folded into the commits they belong to, except the last ones, which came after the branch was pushed.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/baseline_refactor/). Run via Opus 5.6 at inherited effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass; it found two missing unit tests, which are in.</summary>

- [x] What does the user see when it fails? The import form names each item that failed and why, and keeps what was typed.
  <details>

  - **Sample sheet form:** a red alert with the collection's reason. The collection is taken out of the workflow input, and a required input stays empty.
  - **Data landing page:** a list of the failed items, each with its number, name and reason. If some data arrived, it says "Some of the data could not be imported. The rest is in your history." and **Import** is disabled.
  - **Rule-based Data Import:** the same list. **Okay** leads back to the rules.
  - **Galaxy refuses the request:** its reason is shown.
  - **The import can't be checked:** "Could not check the import, trying again." After an error that won't pass, such as a lost login, it says to look in the history, and doesn't call it failed. The workflow input then keeps the sheet's collection.
  - **A row lacks a link:** a message names the row, and nothing is sent.

  Two weak spots, from reading the code: an archive of separate datasets that can't be downloaded still counts as a success, as Galaxy creates no item that says otherwise. So does a failed download into a data library, as the forms only check the history.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they mostly check what the forms show and send.
  <details>

  - **Closest to the implementation:** `FetchLanding.test.ts` checks the filters, `keys` and page sizes of the history requests (lines 131, 157 and 168 to 170). Lines 157 and 168 to 170 keep imports of many datasets cheap. Line 131 is there because the mock ignores the `create_time-ge` filter.
  - **The bug itself,** an `ok` job with a failed item, has a unit test in each of the three forms. The ones for the sample sheet and the rule builder were added after the first version of this checklist, which found them missing.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, in the first commit, but its API test needs `188ff10e03a`, near the end, to pass in CI.
  <details>

  - `38d4b7f0f43` comes first and only adds tests and their helpers.
  - CI refuses failed datasets without a size (`GALAXY_TEST_RAISE_EXCEPTION_ON_HISTORYLESS_HDA`), so `test_fetch_reports_failed_downloads_on_items` fails there until `188ff10e03a` gives them a size of 0. That fix belongs first. It comes late because the branch was already pushed and must not be force-pushed.
  - This is from the diff, the CI settings and the branch's notes. No tests were run for this checklist.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Only the run form changes, mostly when an import made in it fails.
  <details>

  - A collection whose import failed is no longer kept as the input's value, and a required input no longer falls back to its first option.
  - The links in a sample sheet can be edited, and **Import** also takes a value whose cell is still open.
  - The one server change, a size of 0 for failed datasets without a file, is in code that stores the results of any tool that adds datasets to the history by itself. It only applies to items that the tool reports as failed.

  </details>
- [x] Who hits this in practice and what is the evidence? Anyone who imports from links when a server fails for a moment. It was seen on 26.2.rc1 while writing the Galaxy field guides.
  <details>

  - **Sample sheet form:** one of four links answered 504, and the form said "successfully created!".
  - **Rule-based Data Import:** the same with one bad link in a workbook.
  - **API:** an `ok` job after a 504, four times with Zenodo and once with ENA.
  - **Data landing page:** found by reading the code and with a component test, not by a user.

  The notes name no report from another user. The links to the runs are in the [prepared issue](https://galaxy-brain.jmchilton.net/repositories/galaxy/issues_incubator/fetch_failed_download_reported_as_success/raw/).

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes. Ending the job in `error` is simpler, but it would also fail the data that arrived.
  <details>

  - **End the job in `error`:** Galaxy then sets all its datasets to `error`. That was reported as a bug in #8488 and fixed in #11276.
  - **List failed downloads in the job's messages:** clients would still have to know to look there, and the datasets and collections already have the reasons.
  - **Check only the items in the fetch response:** it leaves out datasets in folders and archives and collections without a name, so their failures would be missed.
  - **A smaller branch:** leave out the editable links and the message about missing ones. The form would then name a broken link that can't be corrected there. Both smaller versions are kept as [alternatives](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/).

  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fetch_import_failures_26_2/pr_checklist/). Run via Opus 5.6 at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Unit tests** of each form with an `ok` job and a failed item. Those of the sample sheet and the rule builder fail on the base, because the form reports success.
- **Browser tests** of each form with a broken link, up to the corrected import for the sheet and the landing page. The one for the sample sheet needs the local test HTTP server and is skipped without it.
- **An API test** of everything that the forms rely on: states, reasons, and which items Galaxy links to the job.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Open a workflow with a sample sheet input, click **Create** and choose **Pasted Table**.
2. Paste a few links, with `https://httpbin.org/status/504` among them, and type something into a column of the sheet.
3. Click **Import**. The form shows the reason, the input is empty, and what you typed is still there.
4. Correct the link in the sheet and click **Import** again. The collection is created and selected.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
