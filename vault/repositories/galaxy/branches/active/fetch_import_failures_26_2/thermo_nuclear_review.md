Run via Opus 5.6 at inherited effort.

# Thermo-nuclear review, third round

Reviewed `520a322803f...2d2b9f22a64` as a whole, and most closely what came after `04e7d2f5a41`. The structure from the [first](earlier_drafts/1/thermo_nuclear_review.md) and [second round](earlier_drafts/2/thermo_nuclear_review.md) holds. One thing was worth changing. What users see is the same.

## Fixed

**`partial` had two meanings** (`f2f65373963`). `2d2b9f22a64` also set it if an import can't be checked. Such an import may have brought all of its data or none, so it isn't "partial". What the data landing page needs to know is whether importing again could duplicate data. In `FailedFetch` the field is now called `mayHaveData`. `partial` remains in `fetchImports.ts`, where it is exact: other items of the same job were imported. The landing page's computed value `imported`, which was also true for imports that failed or couldn't be checked, has the new name too.

## Considered and left

- **`uncheckable` next to `failedAsAWhole`.** They differ in one value, but the two names say why. One function with a true/false argument would hide that.
- **A separate status for an import that can't be checked.** All three forms treat it as a failure with one reason, so each would only get another branch.
- **One way to trim links in `SampleSheetGrid.vue`.** `uriRow` turns a list of cells into a row and may trim the identifier, as nothing refers to it yet. `trimmedLinks` corrects rows that are already parsed, where other columns can refer to the identifier. Both get their columns from `uriColumns`. Merging them would bring that difference back as a condition.
- **`missingLinksMessage` in a file of its own, or merged with `makeUrlColumn`.** It is one short function with one use, and reads the same `optional` as the columns. `makeUrlColumn` refuses an edit at once, and the landing page uses it without a check before the import.
- **`importing` in `BuildFileSetWizard.vue`.** Two uses for one reason, which its comment gives. Ignoring the workbook in its handler instead would leave a shortcut that does nothing.
- **The warning that `SampleSheetWizard.vue` now shows in two places.** The two waiting messages differ in text, box and marker. Merging them means asking for the collection twice, or moving the warning out of the blue box.
- **Rejected in earlier rounds** (shared waiting component, `FetchFailures` in the sample sheet, `awaitingSelection`, the builder's own `state`): nothing new speaks for them.

## Noticed, not changed

Only the data landing page stops a second import if the first can't be checked. The sample sheet and the rule builder say to look in the history, but can still import again. They keep what was typed in or the rules that way, and the rule builder already allows it after a partial failure.

No file passes 1,000 lines because of the branch. `RuleCollectionBuilder.vue` and `FormData.vue` were longer before and should be split separately.

## Results

- **Vitest:** the tests of the data landing page, the sample sheet wizard and the rule builder pass (33). No test was added, as only names changed.
- **eslint:** no errors.
- **`vue-tsc`:** no errors, run on `f2f65373963`.

## Not checked

- Browser and API tests. The complete set runs after this step.
- The newest behaviour was read, not tried in a browser: the hidden workbook shortcut and the warning for a sheet without a collection name. The second has no test at all.
