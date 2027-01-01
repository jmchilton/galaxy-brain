Run via Opus 5.6 at inherited effort.

# Thermo-nuclear review

Reviewed `520a322803f...e19bc1a36dd` as a whole. The main problem was the state model of the shared composable; it and what followed from it are restructured in `7b5b712a15e`. What users see is the same, except for one prefix in the rule builder (finding 3).

## Findings that were fixed

1. **`useFetchJobMonitor` spread one state over many refs.** It returned ten values, and the forms had to know which combinations exist. Two polls and three watchers passed the import on from one to the next through a mutable `jobToCheck`. Now there is one `fetchState`: `idle`, `waiting` (perhaps with a warning), `imported`, or `failed` (reason, failed items, whether other data arrived). One poll reads the job until it ends and then checks its items. `fetch.ts` went from 185 to 135 lines.
2. **`useJobWatcher` wasn't worth keeping.** Nothing else used it. The new poll asks the job store directly. It still isn't the store's own poll, which gives up after a few server errors.
3. **The forms chose between two kinds of failure themselves.** `FetchFailures.vue` now takes the failed state and shows either the list or the single reason. The rule builder therefore also puts "Error importing data:" before a single reason, as the landing page did.
4. **The sample sheet needed three watchers in the right order.** `fetchAndWatch` now returns the response, so the collection is announced right there, and one watcher handles the end. The condition "sheet was sent" was written twice and is now one computed value.
5. **`fetchImportFailures` was one long function** with nested functions and variables changed along the way. Datasets and collections now have a function each, which picks the import's own items and then the failed ones. The cases (unlinked, placeholder, unnamed) each have one named condition, and the rule for unlinked items is explained once. The file is longer (147 to 194 lines), mostly types and signatures. The requests are the same, but datasets and collections are now asked for at the same time.
6. **The rule builder passed the job along with `onCreate`**, which no listener uses. Removed, with the outdated comment in `BuildFileSetWizard.vue`.

## Findings that were rejected

- **A shared component for waiting, warnings and failures in all three forms.** What is left in common is one line for the warning. The texts, the markers and the layout around it differ.
- **`FetchFailures` in the sample sheet.** It imports one collection, so a list would have one entry, and its alert also shows errors of the other way to create a sheet.
- **Merging the rule builder's own `state` with `fetchState`.** It also covers building from existing datasets and errors in the rules.
- **Fewer cases in `fetchImports.ts`.** They come from what the server doesn't link or name. Only a server change would remove them.
- **`awaitingSelection` in `FormData.vue`.** One more flag in a big component, but it is set and cleared in one place each, and no existing value says the same.

## RuleCollectionBuilder.vue

Better than before the branch. Its own polling with axios is gone, and the import is one call and one watcher. It has 2,130 lines, as many as before.

## Outside the scope

- `RuleCollectionBuilder.vue` and `FormData.vue` (1,499 lines) should be split.
- The type of `output_collections` is a minimal one, so the sample sheet still needs a cast. The response of the fetch API has no model on the server.
- Each poll of the job still returns the whole request (see the performance debrief).

## Results

- **Vitest:** the three forms, CollectionCreatorIndex and FormData pass (121 tests). In the first run on the busy machine, four FetchLanding tests hit the 5 s limit. New test: a form that is closed before Galaxy accepts the request doesn't start polling. It fails if the poll is started directly instead of by the watcher.
- **Playwright:** all seven tests pass, but not in one run. Five passed in the first. `test_edited_fetch_grid_cells_reach_request` failed there when the browser tab crashed during a screenshot, and `test_private_landing_claimed_with_client_secret` couldn't load the page within 30 s. Both passed when run again with less load.
- `vue-tsc` and eslint: no errors.

## Not checked

- Selenium, and the API test, as no server code changed.
- The times from the performance debrief weren't measured again. The unit tests check the filters, keys and pages of the requests.
- An import request with both datasets and collections in the browser.
- Two existing ChIP-seq browser tests use the sample sheet form too and weren't run.
