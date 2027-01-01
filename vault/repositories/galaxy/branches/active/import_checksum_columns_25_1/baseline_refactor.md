No further refactoring of the base branch was done. The two refactorings from the last round are still in front of the fixes. This round's one is at the end, because pushed commits aren't rewritten.

Run via opus at high effort.

## What changed in the history

The commit `0c86cd1009b`, not pushed yet, was called a simplification of tests but also changed the sample sheet grid. It is now two commits. Together they make the same files as before.

| | Commit | |
| --- | --- | --- |
| 1 | `c4bdfd88b11` | Baseline tests |
| 2 | `1dadeee84e5` | Refactoring: table of hash functions |
| 3 | `a7c5d1787bf` | Refactoring: groups of checksum columns |
| 4 | `3a966e2380d` | SHA columns of the rule builder |
| 5 | `125596ffff8` | Blank checksum cells |
| 6 | `e67079817ad` | Second checksum column of a sample sheet |
| 7 | `f2995c6fc7d` | Every tag column of a sample sheet |
| 8 | `0e52ec6a9cc` | From 26.2: columns of fetch workbooks |
| 9 | `47235871cf5` | From 26.2: columns of sample sheets |
| 10 | `1290029e0cd` | From 26.2: delimiter from whole lines |
| 11 | `0a7816e0ca5` | From 26.2: short text rows |
| 12 | `2b07839e845` | Uppercase checksums |
| 13 | `8aa31ac96fb` | The refusal |
| 14 | `52ced7f0f97` | Limit of the line length |
| 15 | `8d7cfe9c09e` | Numbers in tag cells |
| | | *Not pushed yet:* |
| 16 | `92f5f154f7d` | The grid waits for its request (split off) |
| 17 | `c1b7de83fcb` | Simpler workbook tests (the rest) |
| 18 | `928f34745fe` | Checksums in the screenshot, was `fb084d97501` |
| 19 | `e74afd2f9d8` | Refactoring: cells of extra columns read in one place |

## The order I would choose

If the branch could be rewritten, it would have 15 commits:

1. **Baseline tests**, with the simplifications of 17.
2. **Refactorings:** 16, then 2 and 3.
3. **Fixes**, as now, with these changes:
   - 19 folded into 6 and 7
   - 15 folded into 7
   - 18 folded into 4
   - 14 right after 10, still its own commit, because the pick stays as it is
4. **The refusal** last.

Only the number of commits and their order would differ. The refusal can be dropped alone either way.

Commit 19 can't simply move to the front: what it joins exists only since the fixes 6, 7 and 15.

## Left where it was

- **The picks** could be split into a refactoring and a fix, but they should stay as they are in 26.2.
- **Collecting the checksums of a file in the upload job** could be its own function. `collection_bad_checksum_25_1` already has one.

## Checks

The refusal reverts without conflicts on the head, and the remaining parser tests pass then. See the [review](thermo_nuclear_review.md) for the rest.
