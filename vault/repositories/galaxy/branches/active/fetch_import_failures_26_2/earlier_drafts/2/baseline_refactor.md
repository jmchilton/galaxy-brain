Run via Opus 5.6 at inherited effort.

# Baseline refactor, second round

One more refactoring now comes before the features: the sample sheet describes its link and identifier columns in one list. Two small fixes that stand on their own were moved there too. The branch went from 17 commits, of which the last nine corrected each other, to 12 with the same final code.

The state before is kept in the local branch `fetch_import_failures_26_2_before_baseline_2` (`fe21a100581`). Both have the tree `6162386c698308273428a7b32fd9734aaa2f8ce7`.

## The series

| Commit | What | Compared with before |
|---|---|---|
| `38d4b7f0f43` | **Baseline tests** for imports in the import forms and the fetch API | with the later addition to the API test |
| `4d7eb18db74` | **Refactoring:** tidy the browser tests of the data landing and the sample sheet form | same patch |
| `615c5885f7d` | **Refactoring:** follow an import as one state in the import forms | same patch |
| `044e9ed8a4f` | **Refactoring:** describe the first columns of a sample sheet once | moved from the end, without the editable links |
| `bf8f5788ff6` | **Fix:** retry API requests after timeouts and a proxy's own errors too | moved from the end |
| `ac050d60614` | **Fix:** import values whose cell is still open in the import forms | new commit, taken from two others |
| `fa803d5eaf9` | Leave a required input empty after its import fails (older review branch) | same patch, author and date |
| `0025962b970` | Keep the sample sheet wizard when a history refresh fails (older review branch) | same patch, author and date |
| `a9a4be19510` | Document that a fetch job is ok even if a download failed | same patch |
| `9fea88f7a08` | **Feature:** report data that failed to import in the import forms | with its corrections |
| `28cf005ac75` | **Feature:** report data that failed to import in the rule builder too | with its corrections |
| `04e7d2f5a41` | **Expansion:** let broken links be corrected in the sample sheet | with its corrections |

## The new refactoring and the two fixes

- **Columns of the sample sheet** (`SampleSheetGrid.vue`): `URI_COLUMNS` replaces the separate headers and fields, and pasted rows are read in its order. The links stay read-only here. Which link is optional is added by the last commit, the first to need it. Two differences that users don't see: a missing second link is stored as an empty text instead of `undefined`, and the error thrown for an unsupported collection type has another text.
- **Errors that may pass** (`isRetryableApiError`): this changes the history and job stores too, so it isn't a refactoring. The forms now use the function from the start, instead of a list of their own that was removed again.
- **Open cells:** clicking Import ignored a value whose cell was still open. Both grids had this problem on the base. The commit has no test of its own, as the unit tests use a stand-in for the grid. The browser test of a corrected link on the data landing page, which comes with the first feature, covers it.

## Choices

- **Editable links are the last commit,** so they can be split off by dropping it. It includes the same handling of links on the data landing page (spaces removed, can't be emptied), as both grids share that code, and the edited links and identifiers in the downloaded spreadsheet.
- **Going back in the rule wizard while importing** is part of the rule builder's commit. It was possible before, but matters because a failure is reported now.
- **The duplicate test that a closed form stops polling** stays in the refactoring, where it's the only one. The first feature replaces it by one that checks more.
- The comment in the API test says what the forms ask for. They only do so from the first feature on.

## What ran where

| Commit | Vitest | Other |
|---|---|---|
| `38d4b7f0f43` | 32 passed (sample sheet wizard, landing folder, rule builder) | API test `test_fetch_reports_failed_downloads_on_items` passed |
| `044e9ed8a4f` | 39 passed (sample sheet folder) | `vue-tsc`: no errors |
| `bf8f5788ff6` | 100 passed (errors, retry gate, job and history stores) | |
| `ac050d60614` | 50 passed (sample sheet and landing folders) | |
| `fa803d5eaf9` | 101 passed (FormData) | |
| `0025962b970` | 118 passed (FormData, CollectionCreatorIndex, sample sheet wizard) | |
| `9fea88f7a08` | 523 passed (all related folders) | `vue-tsc`: no errors |
| `28cf005ac75` | 293 passed (landing and collections folders, rule builder, `src/api`) | |
| `04e7d2f5a41` | 155 passed (landing and collections folders) | tree identical to the one before |

eslint has no errors and prettier nothing to change in the client files of each of these commits. The same goes for ruff and black and the Python files of the four commits that changed them.

## Not checked

- The browser tests weren't run at any commit. The final code is the one from before this step, but the tests of `9fea88f7a08` and `28cf005ac75` haven't run without the commits after them.
- `4d7eb18db74`, `615c5885f7d` and `a9a4be19510` weren't tested again, as their patches are the same.
- `vue-tsc` ran only where the table says so. mypy was not run.
