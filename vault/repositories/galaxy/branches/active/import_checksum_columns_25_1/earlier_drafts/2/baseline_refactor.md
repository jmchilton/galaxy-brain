Two refactorings of the base come before the fixes: a typed table of hash functions for the sample sheet grid, and a function that groups the checksum columns of a fetch workbook by type. The second is new in this round.

Run via opus at high effort.

## The refactoring commits

They follow the baseline tests, and neither changes behavior.

1. **`c713abb7a93` "Look up the hash functions of sample sheet checksums in a typed table"** adds `checksumColumns.ts`. `SampleSheetGrid.vue` uses it in place of four branches. The SHA fix then points the rule builder at the same table.
2. **`869ab7930d7` "Group the checksum columns of fetch workbooks by type"** adds `_hash_columns_by_type` to `workbooks.py`. The code that splits the rows of pairs uses it in place of its own loop. The refusal then uses it too, so its commit only adds lines and can be dropped without touching the split. If it is dropped, this commit can stay or go.

## The history

| | Commit | |
| --- | --- | --- |
| 1 | `2ee27928a69` | Baseline tests |
| 2 | `c713abb7a93` | Refactoring: table of hash functions |
| 3 | `869ab7930d7` | Refactoring: groups of checksum columns |
| 4 | `c58f85e8964` | SHA columns of the rule builder |
| 5 | `d30f9971254` | Blank checksum cells |
| 6 | `51367008940` | Second checksum column of a sample sheet |
| 7 | `c6d2670d394` | From 26.2: columns of fetch workbooks |
| 8 | `916b4a81d87` | From 26.2: columns of sample sheets |
| 9 | `8ca0590c9da` | From 26.2: short text rows |
| 10 | `26b7a7674d2` | Uppercase checksums |
| 11 | `f385d77d472` | The refusal |

The three picks have the same changes, authors and messages as before.

## Left where it was

- **Reading columns from their own positions.** The picks could be split into a refactoring and a fix, but they should stay as they are in 26.2.
- **Collecting the checksums of a file in the upload job** could be a function of its own. `collection_bad_checksum_25_1` already does that, so a second version here would only conflict.
- **The export of `columnToRowKey`** stays with the second checksum column, its only new user.
- **The rule builder's move to the table** is the SHA fix itself, because its own names were wrong.
- **The label on the wizard's file input and the new selectors** stay with the SHA fix, whose browser test needs them.

## Checks

At each commit, the tests of both parsers and of the upload job pass. The client checksum tests pass at each commit that changes the client. The browser test passes on the head. See the [review](thermo_nuclear_review.md) for the rest.
