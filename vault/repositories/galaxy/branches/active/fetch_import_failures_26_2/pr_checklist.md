Run via Opus 5.6 at high effort.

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

  The notes name no report from another user. The links to the runs are in the [prepared issue](../../../issues_incubator/incubating/fetch_failed_download_reported_as_success/raw.md).

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes. Ending the job in `error` is simpler, but it would also fail the data that arrived.
  <details>

  - **End the job in `error`:** Galaxy then sets all its datasets to `error`. That was reported as a bug in #8488 and fixed in #11276.
  - **List failed downloads in the job's messages:** clients would still have to know to look there, and the datasets and collections already have the reasons.
  - **Check only the items in the fetch response:** it leaves out datasets in folders and archives and collections without a name, so their failures would be missed.
  - **A smaller branch:** leave out the editable links and the message about missing ones. The form would then name a broken link that can't be corrected there. Both smaller versions are kept as [alternatives](index.md#alternatives).

  </details>
