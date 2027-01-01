Run via Claude Opus 5.6 at high effort.

# Refactoring before the fix

Two refactorings of the base come before the fixes: the sheet's rows are built as a new list, and the code that names samples moves to one file. Neither changes what Galaxy does.

I built and tested the new order in a scratch copy. Its last commit has exactly the code of `c0e370bf2bc`, so the code itself didn't change, only the history.

## Order of the commits

| | Commit | Files | Identifier tests |
|---|---|---|---|
| 1 | Baseline tests | the first three tests of `SampleSheetIdentifiers.test.ts` | 3 pass |
| 2 | Fill the sheet with the pairs that the pairing step shows (picked from 26.1) | `usePairing.ts`, `SampleSheetWizard.vue`, one line in `workbooks.ts`, test of custom filters | 4 pass |
| 3 | **Refactoring:** build the rows as a new list | `useSampleSheetGrid.ts`, `SampleSheetGrid.vue`, `DisplayCollectionAsSheet.vue` | 4 pass |
| 4 | **Refactoring:** name samples in one place | new `sheet/identifiers.ts`, `workbooks.ts`, `SampleSheetWizard.vue` | 4 pass |
| 5 | Use a sheet that is dropped on the open one | `SampleSheetGrid.vue`, 1 test | 5 pass |
| 6 | Give each row its own identifier | `identifiers.ts`, `SampleSheetWizard.vue`, 9 tests | 14 pass |
| 7 | Keep the given names of pairs | `SampleSheetWizard.vue`, 1 test | 15 pass |
| 8 | Refuse missing or repeated identifiers | `identifiers.ts`, `SampleSheetGrid.vue`, 1 test | 16 pass |
| 9 | Ignore the `Name` column | `SampleSheetGrid.vue` | 16 pass |
| 10 | Browser tests | `navigation.yml`, `test_workflow_run_inputs.py` | 16 pass |

## The refactorings

- **Rows as a new list (3).** The functions that build rows return them, instead of filling a list they are given. The sheet was also filled twice on opening, and watched for new rows in a way that never noticed any. It's filled once now. Commit 5 is then small: it watches properly, and computes the extra columns.
- **Names in one place (4).** `withAutoListIdentifiers` and the function for file names move to `sheet/identifiers.ts` as they were, mistakes included. The code for automatic pairs in the wizard becomes `rowsForPairs` there. Commit 6 then shows only how the names change.

## Not a refactoring

- **`enforceColumnUniqueness`** replaces the sheet's own copy in commit 8. The copy never refused anything, so using the shared function changes behaviour.
- **The picked commit (2)** fixes a bug of its own. It stays separate and early, because 26.1 already has it.

## Checks

- **The refactorings keep the old behaviour.** I ran the final tests before and after both of them, without the one for dropped sheets. The same 11 fail each time, with the same wrong names.
- **Each commit** passes its identifier tests, ESLint (only warnings about old code) and prettier. Commits 3 to 9 pass `vue-tsc`.
- **All tests of `Collections` and `Landing`** pass after commit 4 (32) and at the end (44).
- **Browser tests** weren't run again, because the final code is the code they passed on. The commits in between weren't tried in a browser. The read-only view of a collection, which commit 3 touches, has no component test.
