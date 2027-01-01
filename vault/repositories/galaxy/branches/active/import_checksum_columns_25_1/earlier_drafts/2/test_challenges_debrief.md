Run via opus at high effort.

# Test challenges debrief, second round

Every test on the branch now earns its place: each new one fails without its own fix, and the baseline tests pass without the branch. One fix had no test and has one now. Head `716121ca84c`, 10 commits in the same order. Only tests changed.

## Changes

| Commit | Change |
| --- | --- |
| Baseline tests | The test of leftover instructions moved here from the last commit, because it passes without the refusal. It is easier to read now and checks which rows come back |
| Accept uppercase checksums | `test_hash_validate_source_of_download` also runs with an uppercase checksum |
| Refuse one checksum for two files | Dropped the case `Notes,MD5`. It tested the position of columns again, which has its own test |

**The gap:** uppercase checksums are handled in two places. The upload stores them in lowercase, and `verify_hash` ignores case. Undoing the second one broke no test. It matters for deferred datasets that were stored before this fix.

## Tests that stay

- **Columns at their own positions** (both parsers) and **short rows:** as picked, not changed in this round.
- **Uppercase in the upload:** checks that the file passes and that the stored checksum is lowercase. Each part fails without its own line.
- **Refusal:** three sheets, for one column, one column each of two kinds, and three columns. The message reaches the wizard through its existing alert, so there is no E2E test for it.
- **Client tests:** they check the request that is sent. The mock of `app` stays, because 25.1 reads the history from that global. 26.2 uses the history store there, so the mock can go when merging forward.
- **E2E test:** still one. The newer changes are in the parsers and the upload job, where unit tests cover them.

## Checks

| Without | Fails, at its own assertion |
| --- | --- |
| Each picked commit | Its one test |
| Uppercase commit | Its two tests |
| Refusal | Its three cases |
| The refusal's check that a cell looks like a checksum | The test of leftover instructions |
| The client fixes (components of `release_25.1`) | 5 of 8; the 3 baseline tests pass |

On the head, 87 Python tests in the four changed files and the 8 client tests pass. In the baseline commit, all 18 tests of the fetch parser pass. black, isort, ruff and mypy pass. `vue-tsc` and ESLint weren't run, because no client file changed.
