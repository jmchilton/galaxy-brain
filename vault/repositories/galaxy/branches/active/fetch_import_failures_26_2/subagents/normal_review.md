Run via Opus 5.6 at inherited effort.

# Normal review of `fetch_import_failures_26_2`

Reviewed `520a322803f...f362527d0e5`, commit by commit. Nothing in the worktree was changed.

The approach is right, and the common cases work as read: datasets listed directly in the request, and named collections. The gaps are in items that only exist once the job runs. Two of them still show the green success message.

"Confirmed" below means read in the code plus, where stated, a small script run against this worktree's Python (in-memory database, no Galaxy server). No finding was reproduced in a browser.

## Findings

### 1. High: failed datasets inside a nested element or an archive are never found

`client/src/api/fetchImports.ts:88` (`creating_job === job.id`)

**Scenario:** a data landing has an `hdas` target with a nested element, `{"name": "dir", "elements": [<good link>, <504 link>]}`. The job is `ok`, the second dataset is in error, and the page says "Data imported successfully." The same goes for any dataset in error that came out of an archive (`elements_from`).

**Why:** `persist_hdas` creates these datasets while the job runs. `JobContext.add_datasets_to_history` and the store import only set `Dataset.job`; neither adds a job output association. The API's `creating_job` is read from those associations, so it is `null` for these datasets.

**Confirmed:** by script. A dataset added the way `add_datasets_to_history` does it has `dataset.job` set and `creating_job` `None`; one that is precreated as a job output has the job. `do_fetch` on the nested request gives the inner error without an `object_id`, so it becomes a new dataset.

The unit test "finds failures that the fetch response doesn't name" passes only because its mock gives the archive's dataset `creating_job: "job-1"`, which the server doesn't return.

**Fix:** make the server report the job, either by adding the output association for discovered datasets or by letting `creating_job` fall back to `dataset.job` (the comment on that property says this was tried and broke unit tests). Then cover a nested or archive target with an API or E2E test instead of the mock.

### 2. Medium: a collection whose name is `null` is missed

`client/src/api/fetchImports.ts:98` (`name === UNNAMED_COLLECTION`)

**Scenario:** a file landing (`POST /api/file_landings`) requests a collection without a name, and one link fails. The page reports success.

**Why:** `file_landing_payload_to_fetch_targets` sets `name=None` explicitly, so `"name": null` stays in the landing and in the fetch request. `data_fetch.py` copies it, and `unnamed_output_dict.get("name", "unnamed collection")` then returns `None`, not the default. The collection has a null name and no job. `name: ""` goes wrong the same way.

**Confirmed:** by script up to the output of `do_fetch` (`"name": null` with the error message), and a collection with a null name can be stored. The last step, the comparison in the client, is read.

**Fix:** use `unnamed_output_dict.get("name") or "unnamed collection"` in `collect_dynamic_outputs`. Better, set the job on collections created there, so that the client can drop the match by name (see 6).

### 3. Medium: the rule builder can wait forever without a message

`client/src/components/RuleCollectionBuilder.vue`, `fetchFailed` watcher; `client/src/composables/fetch.ts`, `useJobWatcher`

**Scenario:** the session expires during an import, or the history contents request keeps failing. The old polling showed an error at the first failed request. Now the form stays on "Datasets submitted to Galaxy for creation", and only the wizard's own navigation leads out of it.

**Why:** the rule builder only uses `fetchFailed`, which leaves out check errors on purpose. The other two forms also show `fetchError`. Separately, `jobRequestError` can never be set: `jobStore.fetchJob` catches its errors and returns `undefined`. So a job that can't be read is silent in all three forms. That part is older than this branch, but the rule builder now inherits it.

**Confirmed:** by reading.

**Fix:** show `fetchError` in the rule builder's `wait` state, without leaving that state. Take `jobRequestError` from the `error` that `useJobDetails` returns.

### 4. Medium: `partial` is a guess for nested and archive targets

`client/src/api/fetchImports.ts:105`

`requestedItemCount` returns `undefined` for these, and `partial` is then always true.

- **Everything failed:** the page says "The rest is in your history", hides the grid and disables **Import**, although nothing was imported. Today finding 1 hides this for datasets; fixing 1 exposes it. It already happens when such a target is next to a collection that failed.
- **An element with its own `elements_from`** is counted as one item, but can become many. One failure out of three then reads as "The data could not be imported."

**Confirmed:** by reading.

**Fix:** count what the job created instead of what was requested. Leave out the `state-eq error` filter, take the job's items, and set `partial` if any of them didn't fail. That also removes `requestedItemCount` and `isNested`.

### 5. Medium: some statements in the API description aren't true

`lib/galaxy/webapps/galaxy/api/tools.py`, `FETCH_DESCRIPTION`

- "a dataset that could not be imported has the `state` `error`": not if an archive for an `hdas` target can't be downloaded. Then no dataset is created and the reason is lost. Script: `elements: []` plus an `error_message` that `collect_dynamic_outputs` ignores for `hdas`. If the archive is one element among others, the other elements aren't imported either.
- "a collection with an element that could not be imported has the `populated_state` `failed`": not with `allow_failed_collections`, which the proposal asked to mention, and not for a wrong checksum. In that case the collection is `ok` on 26.2 (known, [its own issue](../../../../issues_incubator/incubating/collection_bad_checksum_not_failed/index.md)).
- "The response lists the datasets in `outputs`... It can't list collections without a `name`, or the datasets of an archive": library datasets aren't listed either, nor are datasets in nested elements. `outputs` also seems to contain the collections, since `create_job` tests for a `collection_type` attribute that they don't have (read, not run).

**Fix:** say what a client should do when nothing was created, name the two exceptions, and add library and nested items to the last paragraph. The comment on `useFetchJobMonitor`, "`fetchComplete` is only set if all of them were imported", needs the same limit.

The landing page also still says "Data imported successfully." for the archive that can't be downloaded. The proposal leaves that out of scope. Once finding 1 is fixed, the client could notice that a job created nothing for an `hdas` target.

### 6. Low: an unnamed collection of another import can be reported

`client/src/api/fetchImports.ts:98`

**Scenario:** two imports of unnamed collections run in the same history, and the other one fails after this one was sent. Its collection has a higher `hid` and a later `create_time`, no job and the same name, so this form lists it as its own failure.

**Confirmed:** by reading. Rare. Setting the job on the server (finding 2) fixes it.

### 7. Low: Import stays active in the rule wizard during and after an import

`client/src/components/Collections/BuildFileSetWizard.vue` never passes `is-busy`.

**Scenario:** click **Import** twice. Two fetch jobs run, as before this branch. What's new is that the second call resets the shared monitor, so failures of the first import are never shown. After a partial failure the button also works without going back to the rules, and imports the good files again. The landing page disables its button for that reason.

**Confirmed:** by reading.

**Fix:** pass the builder's `wait` and `error` states to `is-busy`, as the sample sheet wizard does.

### 8. Low: wording

- A refused request on the landing page reads "Error importing data: Error importing data: URL is not allowed", because both `FetchLanding.vue` and `fetch.ts` add the prefix. The prefix is old, but the branch is what makes the reason visible.
- While a check is being retried, the sample sheet form shows "Failed to create sample sheet collection..." next to "its data is being imported". It clears once the check works. A failed check deserves its own, milder text.

### 9. Low: an idle timer for every rule builder

`useJobWatcher` starts polling as soon as it is set up, even without a job: every 3 seconds it calls a handler that returns at once. The rule builder now has this for all its uses, including those that never fetch. `RuleBasedCollectionCreatorModal.js` never unmounts the builder, so each opened modal leaves a timer and a `visibilitychange` listener behind.

**Confirmed:** by reading. No requests are sent. **Fix:** only start when `jobId` is set.

## Checked and found fine

- **Datasets listed directly, named collections, several such targets:** each is linked to its job, and `partial` is right. The collection count is right for `elements_from` too, as one collection is made.
- **Bounds:** items made while the job runs get a higher `hid` than the precreated ones, and a later `create_time` than the job. The server's date filter accepts the format. The contents request has no default limit.
- **Library targets:** the client ignores them, but the server refuses them in data landings and the other forms don't send them.
- **Watchers:** both are disposed with the component. A second import clears the first one's state, and the same error twice is still shown twice. Returning to the tab doesn't start a second check. A failed check is retried and then clears.
- **Rule builder, other uses:** existing datasets, library datasets and `collection_contents` don't go through the monitor and are unchanged. Closing the modal during an import behaves as before. The new **Okay** button in wizard mode is an improvement; before, only the wizard's own navigation led out of the error.
- **`v-show`:** the grid has a single root element, and both wizards block a second submit while it is hidden. No side effect found.
- **`upload.ts`:** `outputs` is now flat. Its reader, `uploadResponse.ts`, walks nested arrays, so nothing changes.
- **The last two commits** fit. Without the first, a failed sheet is replaced by another collection in a required input. Without the second, a failed history refresh removes the wizard together with the monitor this branch relies on. `awaitingSelection` is set after the setter clears it, and any new choice resets it.

## Not checked

- No browser, Galaxy server, API test, E2E test, vitest or type check was run.
- The new E2E tests were read, not run.
- How the grids look when shown again after being hidden.
- Whether `schema.ts` matches a fresh build.
- How often a file inside a downloadable archive fails by itself. A bad link in a nested element is the sure way to see finding 1.

## What was done about it

Added by the implementing agent after the review. Finding numbers as above.

1. **Fixed in the client.** Datasets that only the running job creates have no `creating_job`, so they now count when the request can lead to such datasets (nested elements, archives, directories). `creating_job` itself wasn't changed: reruns, error reports and the display of sanitized output use it too. A new API test against a running Galaxy confirms the missing link and the failed state.
2. **Fixed in the client:** a collection without a name is matched as well. The API test confirms that `"name": null` gives one.
3. **Fixed:** all three forms now show that a check failed and is being tried again. `jobRequestError` comes from the job store.
4. **Fixed:** `partial` counts the items that exist, not those requested.
5. **Fixed:** the API description names the exceptions and the items missing from the response.
6. **Accepted:** unlinked items of an import running at the same time can be listed too. Without a link from the server the choice is between that and missing a failure.
7. **Fixed:** the rule wizard's Import button is disabled while importing and after an error.
8. **Fixed:** one prefix, and a separate text for a check that is tried again.
9. **Fixed:** the job is only polled when there is one that hasn't ended. The listener of a modal that is never unmounted is still there.

The E2E tests found one more problem: the sample sheet grid lost what was typed into it as soon as the import started, although it stayed on the page. The run form passes equal but new column definitions when it selects the collection, and the grid then starts over. The wizard now keeps the old definitions if they are equal.

The API test also showed that a nested element gives an extra, empty dataset with the name of the folder. That is how the server handles such requests and isn't changed here.
