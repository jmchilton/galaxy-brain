Run via Opus 5.6 at inherited effort.

# Baseline refactor, third round

No new refactoring of the base was needed. The commit with baseline tests and the three refactorings from the earlier rounds still come first. Of the eight commits after the second round, seven were folded into the commits they correct and one stays as the last of the series. That leaves 13 commits with the same final code.

The state before is kept in the local branch `fetch_import_failures_26_2_before_baseline_3` (`f2f65373963`). Both have the tree `9398c027bf074b093b7b4af9fa028b0742d1f862`. Nothing was pushed.

## The series

On `520a322803f` (`release_26.2`):

| | Commit | What | Before | Folded in |
|---|---|---|---|---|
| 1 | `38d4b7f0f43` | **Baseline tests** for imports in the import forms and the fetch API | same commit | |
| 2 | `4d7eb18db74` | **Refactoring:** tidy the browser tests of the data landing and the sample sheet form | same commit | |
| 3 | `71e21acac49` | **Refactoring:** follow an import as one state in the import forms | `615c5885f7d` | `a53d552a6cc` |
| 4 | `2da241a7473` | **Refactoring:** describe the first columns of a sample sheet once | `044e9ed8a4f` | |
| 5 | `892fed51032` | **Fix:** retry API requests after timeouts and a proxy's own errors too | `bf8f5788ff6` | |
| 6 | `ba0983b6d9b` | **Fix:** import values whose cell is still open in the import forms | `ac050d60614` | `5e0dac6de58` |
| 7 | `397ac0e0b1f` | **Fix:** leave a required input empty after its import fails (older review branch) | `fa803d5eaf9` | |
| 8 | `79f4c1ccd77` | **Fix:** keep the sample sheet wizard when a history refresh fails (older review branch) | `0025962b970` | |
| 9 | `e3e3182e181` | **API documentation:** a fetch job is ok even if a download failed | `a9a4be19510` | |
| 10 | `32bd039acf8` | **Feature:** report data that failed to import in the import forms | `9fea88f7a08` | `2d2b9f22a64`, `f2f65373963` |
| 11 | `3d59c703a46` | **Feature:** report data that failed to import in the rule builder too | `28cf005ac75` | `cde60edca14`, `285ae4cfff1` |
| 12 | `4b0bbc30dd6` | **Expansion 1:** let broken links be corrected in the sample sheet | `04e7d2f5a41` | |
| 13 | `7011868b287` | **Expansion 2:** name the sample sheet rows that lack a link | `63151515a8d` | `f0d7eabb28e` |

Commits with nothing folded in have the same patch and message as before. Commits 7 and 8 keep their author, author dates and trailers.

## Choices

- **The browser test helper that clears cells** is part of commit 6. That commit makes grids close a cell on focus loss, and Selenium's `clear()` causes one.
- **`mayHaveData`** has that name from commit 10 on. Nothing had to be split for the rule builder: commit 11 only adds its hint about importing again next to it.
- **Messages:** 6, 10, 11 and 13 now mention what was folded in. Commit 3's message was still right.

## Splitting off the expansions

- **Expansion 2 only:** drop commit 13. The branch then ends at `4b0bbc30dd6`, and nothing else changes.
- **Both:** end the branch at `3d59c703a46`. That is the original scope. Commit 12 also holds the shared handling of links on the data landing page (spaces removed, can't be emptied) and the edited links in the downloaded spreadsheet, so those go too.
- **Expansion 1 only, keeping 2:** this doesn't work by dropping commit 12. Commit 13 needs to know which link is optional, which commit 12 adds (`optional` in `URI_COLUMNS`), and its tests correct links in the sheet. The test file conflicts. The `optional` field would have to move to commit 13 and its test be shortened.
- **As follow-ups:** put 12, or 12 and 13, on a branch on top of `3d59c703a46`.

The older branches `fetch_import_failures_26_2_alt_original_scope` and `fetch_import_failures_26_2_alt_expansion_1` weren't touched. They lack this round's corrections, so use the commits above instead.

## Checks

| Commit | Vitest | `vue-tsc` |
|---|---|---|
| `71e21acac49` | 27 passed (sample sheet wizard, landing folder) | no errors |
| `ba0983b6d9b` | 66 passed (sample sheet folder and wizard, landing folder) | not run |
| `32bd039acf8` | 400 passed (landing and collections folders, FormData, `src/api`, errors) | no errors |
| `3d59c703a46` | 292 passed (landing and collections folders, rule builder, `src/api`) | no errors |
| `4b0bbc30dd6` | 156 passed (landing and collections folders) | not run |
| `7011868b287` | 167 passed (landing and collections folders, rule builder) | not run |

At each of these commits eslint has no errors (only warnings) and prettier nothing to change in the client files the commit touches. The same goes for ruff and black and the Python files.

## Not checked

- Browser and API tests weren't run at any commit. The ones in commits 10 and 11 haven't run without the commits after them.
- `vue-tsc` on `7011868b287`: the test challenge and thermo-nuclear steps report no errors, the latter on `f2f65373963`, which has the same code.
- Commits 4, 5, 7, 8 and 9 weren't tested again, as their patches are the same.
- mypy was not run.

## After this step

Looking at the screenshots and running Selenium led to four small changes, folded into commits 10 and 11: bullets in the list of failures, a clearer hint about importing again, and a browser test that closes the toolbox and pastes its data without tabs. Commits 10 to 13 have new ids since then, and the ids above are the final ones. So the code now differs from the backup branch in those places. mypy finds no errors in the changed Python files. The browser tests ran on the result, see the [implementation debrief](implementation_debrief.md#checks).

Fork CI then led to a 14th commit, `188ff10e03a`. It is a fix that the baseline tests need under CI's strict check, see the [implementation debrief](implementation_debrief.md#fork-ci).
