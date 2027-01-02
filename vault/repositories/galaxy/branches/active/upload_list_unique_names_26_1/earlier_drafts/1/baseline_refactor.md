Two refactorings now come before the fixes: pairs are named in one place, and each upload method builds its upload items once.

Run via Opus 5.6 at medium effort.

The final code is the same as before, at `02bbdf89f73`. Only the history changed.

| Commit | Kind |
| --- | --- |
| Baseline tests for collections made in the upload form | Tests that pass on `release_26.1`, now with those of `buildCollectionElements` |
| Name the pairs of a list in one place | Refactoring |
| Build the items of an upload once | Refactoring |
| Leave pasted texts without content out of the collection settings | Bug fix |
| Keep the name of a pair if it comes up once | Small change of behaviour |
| Keep all files of a list when some have the same name | The fix |

- **Naming pairs:** `buildPairedElements` and `buildCollectionElements` had a copy each of the same loop. Both call `getPairNames` now, which at this point still numbers names by the old rule.
- **Building the items once:** the collection settings and `buildPreparedUpload` get the same items for local files, links, remote files and library datasets. A link that was cleared in the table is no longer counted as a file, but it already blocked the upload. For pasted texts the same step fixes a bug, so it is in that fix with its test.
- **Names of pairs that come up once:** pairs `a`, `a`, `a_1` became `a`, `a_1`, `a_1_1`, and now become `a`, `a_2`, `a_1`. This comes from sharing the numbering code with lists, so it has its own commit. No test covers this case.
