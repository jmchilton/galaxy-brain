Run via Claude Opus 5.6 at medium effort.

# Test challenges debrief, second round

The separator tests of text files had grown one by one and overlapped. They are now one group of four tests, and repeats are gone. Three client tests proved nothing and now do. The changes are in `a7c25d17bd1`. The [first round](earlier_drafts/1/test_challenges_debrief.md) covers the older tests.

## What changed

| Test | Change | Why |
| --- | --- | --- |
| Separator tests in `test_sample_sheet_workbook.py` | Now in `TestSeparatorsOfTextFiles`. The tests for a tab in a cell and for the byte order mark are cases of one test | They check the same thing: cells keep commas and tabs that aren't separators |
| `test_text_file_with_short_rows` (3 cases) | Dropped | The other cases cover short rows with each separator |
| "semicolons, short row" | The first title now has the comma | Nothing failed when the first separator counted instead of the most frequent one |
| "short row" in `test_fetch_workbooks.py` | Dropped | Same code as the sample sheet cases. "blank first row" and "a comma in every row" stay as the checks that the rule-based import uses this code |
| "sends a comma-separated table as it is" in `sampleSheetTable.test.ts` | The texts now have spaces in cells, or a blank line at the top | The result was the same without the code, for commas and semicolons alike |
| "splits a table with tabs" | Now about a comma in a title, with an open quote in a cell | It also passed without the code |
| "splits a table with spaces" | Merged with "keeps blank lines" | Both used spaces |
| "sends a comma-separated table as it is" in `SampleSheetWizard.test.ts` | Dropped | The stronger unit test above covers it |

## Proof that the tests fail without the change

I changed the code only in memory, so the worktree's files stayed as they were.

- **On the base's parser,** seven of the nine cases in the new group fail, and so do both import cases.
- **The two cases of `test_does_not_split_links_at_commas` pass on the base.** They guard against splitting too much, which only the new code for short rows could do. Each fails if its own check is removed.
- **Parser:** I broke it in 19 places. Sixteen make a test fail.
- **Client table functions:** I broke them in 17 places. Sixteen make a test fail.

These four changes go unnoticed. I added no tests, as they are rare or harmless:

- counting blank cells as cells beyond the first row, in a file with short rows
- counting a blank first row for the width, in such a file
- always leaving out spaces after separators in such a file
- a link in a later title of a header row with commas

## Found on the way

A file with tabs or semicolons is still split at commas if all of this is true: its first title has a comma, its rows have different lengths, and every row has the same number of commas. An example is `URI, link` as the title and one decimal comma in each row. The base does this too. I left it.

## Checks

- Both Python files pass (186 tests), also with the parser as it was before `4d8143b57af`, which simplified it during this work.
- The client tests of the sample sheet forms pass (96 tests).
- Trial merges with the three neighbouring branches have the same conflicts with and without this commit. None is in a test file.
