Run via Opus 5.6 at inherited effort.

# Test challenges debrief

Commits: `d3f98472cbe` (client fix with its tests) and `d1987e4605b` (the other tests), on top of `689d7335b73`.

## Two mistakes in the client, found by making the tests realistic

Both are fixed in `client/src/api/fetchImports.ts`.

- **A folder's empty dataset counted as imported.** Galaxy adds an `ok`, empty dataset for a listed folder, linked to the job. If everything in the folder failed, the page said "Some of the data could not be imported" and disabled **Import**. The mock had no such dataset. The same should hold for an archive that is listed as an element (read, not run).
- **Every element of a landing request was taken for an archive.** The server fills in all keys, so each element has `items_from: null`, and the client only looked for the key. Failures of another import running at the same time could be listed even for plain requests. The browser test found this; the unit test's request had no such keys, and now has them.

## Dropped

| Unit test | Covered by |
|---|---|
| FetchLanding: success (a baseline test) | `test_edited_fetch_grid_cells_reach_request` |
| FetchLanding: part of the data failed | `test_failed_download_reported` |
| FetchLanding: repeat after everything failed | new `test_failed_download_corrected_and_imported` |
| RuleCollectionBuilder: lists failures, back to the rules | `test_rules_failed_download_reported`, which now also checks the **Import** button |
| SampleSheetWizard: job ok, download failed | `test_collection_input_sample_sheet_dropped_when_download_fails` |
| SampleSheetWizard: grid isn't rebuilt (compared object identity) | the same test, which checks the typed value |

## Rewritten or added

- **`test_failed_download_reported`** also has a folder with a broken link, so the unlinked dataset is tested in the browser.
- **`test_failed_download_corrected_and_imported`** (new): edit the name, import fails, correct the URL, import succeeds with the edited name.
- **RuleCollectionBuilder** (new): says that it can't check the import, and is done once it can.
- **FetchLanding** (new): the folder's empty dataset.
- **SampleSheetWizard:** the test of a failed status poll now also checks the message.
- **CollectionCreatorIndex:** mocks the API instead of `useHistoryDatasets`.
- **API test:** uses `get_history_contents`, and checks the exact names, states and job links, and the response.

## The mock against the real API

- `outputs` has the collections too. The mock left them out; fixed.
- `creating_job` and `misc_info` are only returned when asked for in `keys`. The mock always returned them; fixed. `populated_state_message` is always there, so the client no longer asks for it.
- A dataset in a folder loses its name if it fails: it is "Unnamed dataset".
- The mock ignores the `create_time-ge` filter and says so. A unit test checks that it is sent; no test checks it against a real server.

## Kept as unit tests

Impractical in a browser: items of another job, a check that fails and is retried, polling that must stop, a running or failed job, a failed history refresh, and a required input with another collection to fall back to. The refused request could be a browser test, but the unit test is cheap.

## Results

- **Vitest:** the four changed files pass (31 tests). FormData.test.ts wasn't changed; it only ran in the check below.
- **Playwright:** all five tests pass. `test_edited_fetch_grid_cells_reach_request` first timed out while loading the page on the busy machine, and passed when run again.
- **API test:** passes. `vue-tsc`, eslint, ruff and black: no errors.

### Without the implementation

Run in a copy outside the worktree, which has been deleted.

- The baseline commit passes on its own (10 tests in its two files).
- With the final tests on the baseline code, 9 tests fail, each at its own assertion: three in FetchLanding, three in SampleSheetWizard, and one each in RuleCollectionBuilder, CollectionCreatorIndex and FormData (required input).
- Two pass there. FetchLanding's "leaves out unlinked failures" guards against listing too much; it fails with `fetchImports.ts` as it was before this round, as does the folder test. FormData's optional case extends an older test.
- The API test also passes without the branch, as it pins down existing behaviour. It belongs in the "Baseline tests" commit if the history is rewritten.

## Not done

- Selenium wasn't run, only Playwright.
- The two sample sheet tests in `test_workflow_run.py` weren't changed or run again, though the client code they use was. Galaxy skips them when it runs against an external server.
- An archive target and a collection without a name have no browser test.
- Seen while reading, not changed: editing the grid of a collection on the landing page drops the collection's name from the request (`tableToRequest` in `fetchModels.ts`).
