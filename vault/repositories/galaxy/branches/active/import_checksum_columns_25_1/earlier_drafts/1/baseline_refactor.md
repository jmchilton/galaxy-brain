One refactoring of the base now comes before the fixes: the sample sheet grid looks up the names of hash functions in a typed table.

Run via opus at high effort.

## The refactoring commit

`251ff44e19a` "Look up the hash functions of sample sheet checksums in a typed table" is the second commit, right after the baseline tests. It adds `checksumColumns.ts` and uses it in `SampleSheetGrid.vue` in place of four branches, one for each hash function. Sample sheets behave as before.

The table used to arrive with the SHA fix, and the grid moved to it in the commit for the second checksum column. Now each fix shows only its own change:

- The SHA fix points the rule builder at a table whose names already work for sample sheets.
- The fix for the second column changes which cell the grid reads, and nothing about names.

The head is `16583e41e08`, with 6 commits instead of 5. Its tree is identical to that of the old head, `433248f1d2f`. The refusal is still last and on its own.

## Left where it was

- **`HASH_COLUMN_TYPES` in `workbooks.py`** stays in the refusal commit. Only the refusal needs a name for that list, so the name should go if the refusal is dropped.
- **The export of `columnToRowKey`** stays with the second checksum column, its only new user.
- **The rule builder's move to the table** can't come first: its names were wrong, so the move is the fix.
- **The label on the wizard's file input and the new selectors** stay with the SHA fix, because only the browser test in that commit uses them.

## Checks

- At each of the 6 commits, the client checksum tests and the parser tests pass.
- ESLint and Prettier pass on the client files of each commit.
- `vue-tsc` passes at `251ff44e19a` and `3990e45849c`. It was not run at `85a06b957dd`, which only changes the rule builder's JavaScript after that.
- A temporary test sent all four kinds of checksum through the grid, for both files of a pair, with blank and padded cells. It passed on the base grid and on the refactored one. It isn't committed, so the final tree stays the same.
- The browser test wasn't run again, because the final tree didn't change.
