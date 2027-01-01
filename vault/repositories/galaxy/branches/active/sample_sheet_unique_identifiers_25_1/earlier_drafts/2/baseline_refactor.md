Run via Claude Opus 5.6 at high effort.

# Refactoring before the fix, second round

Two refactorings of the base come before the fixes for the sheet, as in the [first round](../1/baseline_refactor.md). The pairing code is also simplified before its rules change, but that is not a pure refactoring: it changes the result for some files.

The new order was built and tested in a scratch copy. Its last commit is `266299ed987`, and has exactly the code of `65bdcb066cf`.

## Order of the commits

| | Commit | What was folded in | Tests |
|---|---|---|---|
| 1 | Baseline tests for the identifiers | | 14 |
| 2 | Fill the sheet with the pairs that the pairing step shows (picked from 26.1) | | 15 |
| 3 | **Refactoring:** build the rows as a new list | | 15 |
| 4 | **Refactoring:** name the samples in one place | | 15 |
| 5 | Use a sheet that is dropped on the open one | | 16 |
| 6 | Give each row its own identifier | file names of links with a slash in their query | 25 |
| 7 | Keep the given names of pairs | | 26 |
| 8 | Refuse missing or repeated identifiers | | 27 |
| 9 | Ignore the `Name` column | | 27 |
| 10 | Import the value of a cell that is still open | its browser test is in 13 | 27 |
| 11 | Group files by their names to find pairs | 2 tests | 29 |
| 12 | Don't pair files of different samples | folders, `_1` as a whole number, 7 tests | 36 |
| 13 | Browser tests | the test of numbered pairs, and the shared setup | 36 |

Commits 1 to 5 are unchanged. The tests are those of `SampleSheetIdentifiers.test.ts` and `pairing.test.ts`, and all of them pass at each commit.

## Pairing in two commits

- **Group files by their names (11).** This replaces the loops that compared each file with all others. The rule stays: two names are a pair if they are the same without the first `_1` or `_2`. The change of the rules in commit 12 is then easy to see.
- **What it changes.** The old loops could skip a file after they paired one that matches both filters, such as `reads_2_sample_13.fq`. The skipped file was paired later, or not at all. Copying that fault into the new code would make no sense, so the commit says what changes, and two tests show it.
- **Don't pair files of different samples (12).** This has all new rules: the last or the first `_1`, whole numbers, and files in the same folder first. They work on the same few lines, so I didn't split them.

There is no second commit with baseline tests. Of the new pairing tests, 25.1 only passes the one for files in different folders. It says little without the other test about folders, so both are in commit 12.

## Checks

- **Commit 11 against 25.1:** I compared them on 180,000 random lists of files, with 280,000 pairs. They differ in 2% of the lists, and only if a file matches both filters. With just the skipping corrected in the old loops, there is no difference at all.
- **Commit 12 is needed:** four of its five new tests in `pairing.test.ts` fail with the code of commit 11.
- **Each commit** passes the tests above, prettier and ESLint (only warnings).
- **`vue-tsc`** passes at commits 6 and 11, the two whose types are new in this round.
- **Not run:** the browser tests, because the final code is the same as before. The commits in between weren't tried in a browser.
