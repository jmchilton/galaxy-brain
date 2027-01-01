Run via opus at high effort.

# Test challenges debrief, third round

One test is gone, because it passed without the branch. One client test used to take its whole file down when it failed, and now fails alone. Two new commits, `92f5f154f7d` and `c1b7de83fcb`.

## Changes

- **Dropped `test_load_text_workbook_with_over_long_line`.** It also passes with the delimiter code of `release_25.1` and with the commit picked from 26.2, so it showed nothing about the line limit. `test_sniff_sample_stops_at_an_over_long_line` does: it fails when the limit is undone.
- **`SampleSheetGrid.vue` waits for the request it builds,** and the tests wait for it too. Without the fix for numbers in `Tag` cells, the error stopped the whole test file and none of its 5 tests were reported. Now only the test of numbers fails. Users see no difference.
- **Less repetition:** the two tests of tags share their columns, and `_parse_csv` uses `_text_base64`.

## New tests that stay

| Test | Why |
| --- | --- |
| Two `Tag` columns; a number in a `Tag` cell | Each fails without its own fix. They check the request that is sent. The two E2E tests of the sample sheet grid in 25.1 paste links or start from a collection, so they have no such columns |
| Whole lines for the delimiter; a long sheet of pairs | Picked from 26.2, unchanged |
| The over-long line | Picked, with the lower limit |
| Short rows in a sheet of pairs | Picked, unchanged. Also fails without the delimiter fix, at the number of rows |

The mock of AG Grid stays, because jsdom has no layout. The mock of `app` stays, because 25.1 reads the history from that global.

## Checks

| Without | Fails, at its own assertion unless noted |
| --- | --- |
| The lower line limit | Its one test |
| The delimiter fix, in `load_workbook_from_base64` | 3 tests: the long sheet of pairs, and both short rows of pairs |
| The server code of the branch | 11 tests; baseline tests pass |
| The number fix | Its one test, with the `TypeError` users got |
| The two client components of `release_25.1` | 7 of 10; the 3 baseline tests pass |

On the head, 94 Python tests in the five changed files and 10 client tests pass, and so do `vue-tsc`, ESLint, prettier, black, isort, ruff and mypy. The refusal commit `8aa31ac96fb` reverts without conflicts, and the 22 remaining tests of the fetch parser pass then.

## Left alone

A text sheet with a cell of more than 8,192 characters that isn't in the last column can still be refused or read with a wrong delimiter. `release_25.1` has the same problem from about 1,000 characters on, so the branch makes it rarer. Without the lower limit, such cells are read up to 65,536 characters. Import sheets shouldn't have such cells.
