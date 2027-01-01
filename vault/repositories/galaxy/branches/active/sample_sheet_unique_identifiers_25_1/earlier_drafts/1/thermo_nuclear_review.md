Run via Claude Opus 5.6 at high effort.

# Thermo-nuclear review

Reviewed `89769521328`. Four structural findings held up and are fixed in two commits, `797dbb9c90c` and `c0e370bf2bc`. One of them also changes behaviour: a downloaded spreadsheet keeps its extra columns.

## Changed

1. **Names were made in two places.** The wizard put together the rows and names of automatic pairs itself, and `sheet/identifiers.ts` did it for pasted links in another way. Both are in `identifiers.ts` now, and use one function to number names. The wizard only chooses which rows to show.
2. **Columns after an empty identifier were dropped.** With link, empty identifier and `treated` in a row, `treated` was missing from the spreadsheet that the sheet offers for download. Rows with an identifier kept theirs. All rows do now, and a test covers it.
3. **The grid had its own copy of the check for a name that another row has.** The branch had fixed a bug in that copy. The grid now uses `enforceColumnUniqueness`, which Galaxy already has, and which the grid in 26.2 uses too. A small difference: emptying a cell is refused if another one was emptied already.
4. **Rows were built by filling a list that was passed in,** and the extra columns were set on the side. Now the functions return the rows, and the extra columns are computed. The sheet was also filled twice on opening, and refreshed by hand after a change. Both are gone. The read-only sheet view of a collection shares this code and changed with it.

## Left

- **`identifierForPair` stays next to `guessNameForPair`.** The older function would name `SRR100` and `SRR200` `SRR00`. Its comment says so now. Changing the older one would change all list builders.
- **`usePairing.ts`** is from the commit picked from 26.1.
- **A spreadsheet dropped on a sheet made from an existing collection** has no links, so it can't be imported. I only read the code for this. It was already so before the branch, and 26.2 handles it.

## Merging forward

Take `useSampleSheetGrid.ts` and `DisplayCollectionAsSheet.vue` from 26.2. Its grid needs two things from this branch: the call of `identifierProblem` before sending, and the filter for the `Name` column in `extraColumns`. Everything else about names is in `identifiers.ts` and the wizard.

## Checks

- The component tests of `Collections` and `Landing` pass (44), and `vue-tsc`, ESLint and prettier.
- All 4 browser tests in `test_workflow_run_inputs.py` pass with a new build.
- A one-off browser test dropped a sheet on the open one, saw its rows, imported them, and saw them in the read-only view.
