Run via Opus 5.6 at inherited effort.

# Thermo-nuclear review, second round

Reviewed `520a322803f...8d43caa7bbf` as a whole. The structure from the [first round](../1/thermo_nuclear_review.md) holds: one `fetchState`, one poll, and `fetchImports.ts` for the history requests. The newer commits had three places where one thing was defined twice. Each is fixed in its own commit.

## Findings that were fixed

1. **Two answers to "may this API error pass?"** (`07dc4721191`). `8d43caa7bbf` gave `fetch.ts` its own list of status codes, because the shared `isRetryableApiError` didn't know 408 and the codes that proxies add, such as 522. The gap was in the shared function, so it is fixed there, and `fetch.ts` uses it again. **This reaches beyond the import forms:** the history and job stores now retry after these errors too, at most three times as before.
2. **Links behaved differently in the two grids** (`056346b78fd`). `makeUrlColumn` is in the helpers that both grids share, but only the sample sheet used it. On the data landing page, a link pasted with a space was sent as it is. It now uses the same column: spaces are removed, and a link can't be emptied.
3. **The order of links and identifier was written down separately** for reading pasted rows and for writing the spreadsheet, in `SampleSheetGrid.vue` (`d8b5ec69142`). Both now follow `URI_COLUMNS`. The distinction by collection type when reading rows is gone.

## Findings that were rejected

- **One event for the rule wizard instead of `importing` and `validInput`.** They say different things: after an error the user can go back but not import.
- **The builder's own `state == "wait"` instead of `importing`.** It stays `wait` after a successful import, so the wizard would stay locked.
- **Setting `stop-editing-when-cells-lose-focus` in `useAgGrid`.** That only returns the component and its theme. The other grids that use it weren't part of this.
- **`awaitingSelection`, `FetchFailures` in the sample sheet, a shared waiting component:** as in the first round, nothing new speaks for them.

## Outside the scope

- `BuildFileSetWizard.vue` has an `isBusy` that is set while a folder is listed, but it was never given to the wizard. The sample sheet wizard does this. Before it is connected, `setRemoteFilesFolder` has to reset it after an error too, or the wizard could stay locked.
- `RuleCollectionBuilder.vue` and `FormData.vue` should be split, as noted in the first round.

## Results

- **Vitest:** 153 tests in 11 files pass: both grids, the three forms, the two stores, the retry gate and `simple-error`. The other tests around these errors pass too. New: which statuses may pass.
- **eslint, ruff, black:** no errors.
- **`vue-tsc`:** no errors. This covers `8d43caa7bbf` too.
- **Playwright:** all six tests pass in one run on `d8b5ec69142`: the two of the data landing page that edit cells, the corrected and the ChIP-seq sample sheet, and the failed and the normal import in the rule builder. The corrected link on the data landing page is now pasted with a space.

## Not checked

- Selenium, and the API tests, as no server code changed.
- That the rule wizard's buttons are disabled while importing. A unit test checks the event that the builder sends, but none checks the wizard.
- Emptying a link on the data landing page. The sample sheet's unit tests cover the shared column.
- The stores' retries after 408 or 522. Only the shared function is tested with these codes.
