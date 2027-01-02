Run via Claude Opus 5.6 at high effort.

# Structural review, second round

This round looks mostly at what the [rescope](implementation_rescope_debrief.md) added. The [first round](earlier_drafts/1/thermo_nuclear_review.md) covers the rest. One blocker: the function that finds the separator of a text file took its decisions in a hidden order. It is fixed, with the same results.

## What changed

| Commit | Change | Why |
| --- | --- | --- |
| `4d8143b57af` | `_find_dialect` counts the separators of the first line once. Every decision uses that count | It worked out the same facts in four ways: a sort with a two-part key, a split, a comparison with the first cell, and counts |
| `4d8143b57af` | Whether the line starts with a tab-separated cell is decided before the loop | The question was inside the loop, though only its first pass could answer yes |
| `4d8143b57af` | The error is raised where the file is refused | An error from the loop was kept in a variable and raised ten lines later |
| `435f5d5a563` | The expression in `toTsv` no longer takes in the character before a cell | Its callback had three values and an optional one that is never missing. It has two now |
| `435f5d5a563` | `hasCommaSeparatedHeaderRow` stops splitting after the first line | It split the whole text to read one line |

The order is now: ask the sniffer for tabs; if the first separator isn't a tab, ask for the others as they come in the line; then let the first line decide; then refuse what can't be told from links and names.

## How I checked that results are the same

- **Separator:** the old and new function gave the same dialect or the same error for 90,000 generated texts, half of them tables and half random characters. My first version of this comparison was broken and could not see a difference, so I repaired it and added a control. With one rule changed on purpose, it reports 44 differences in 15,000 texts.
- **Pasted tables:** the old and new client code gave the same result for 600,000 generated texts. The control reports 4,717 differences in 50,000.
- **Against the base:** of 12,000 generated tables, both parsers read all that the base reads, and five more.

## What didn't change, and why

- **The sniffer stays.** The first line alone could decide every case, and the code would be shorter. But that changes which files are read, so it isn't for this round.
- **`_excel_dialect` stays a function.** The `csv` module wants a class, and two places need one.
- **`_has_cells_beyond_first_row` reads the whole file.** One longer row anywhere means that the separator is wrong. It only runs for commas and semicolons with uneven rows.
- **`fixed_column_count` stays a parameter that text files ignore.** Only Excel files stop at an empty title. The docstring of the protocol says what it means.
- **The client and the parser both look at the first line for commas.** The client must know if it should send the table at all.

## Merging

Trial merges show the same conflicts as before: two places in `SampleSheetGrid.vue` with `workbook_header_words_26_2`, and one in `SampleSheetWizard.vue` with `fetch_import_failures_26_2`.

## Checks

The unit tests of both parsers (190) and the client tests (97) pass. They ran while another agent had uncommitted edits in the test files, so these aren't the numbers of a commit. Black, isort and ruff pass for the parser, prettier and eslint for the client file. Mypy reports one error, in `notification.py`, which this branch doesn't touch. I didn't run `vue-tsc` or browser tests.

<details><summary>The review</summary>

### Blocker, fixed

1. **`_find_dialect` hid its order of decisions.** A test for tabs sat in a loop over separators but didn't depend on the separator. A second test for tabs came after the loop. `sniffer_error` was set in the loop and raised at the end. A reader had to run the loop in their head to see that the first test matters only once.

### Smaller, fixed

2. **The callback in `toTsv`** had `unclosed?.replaceAll`, for a value that is always there when it is used. The cause was the separator in the match. A lookbehind leaves it out. The client already uses one in `redirect.ts`, so this asks nothing new of browsers.
3. **`hasCommaSeparatedHeaderRow`** split the whole text.

### Looked at and fine

- **`readSampleSheetTable`** is simpler than in the first round. It no longer needs the number of the sheet's own columns, and the filling up of short rows is gone.
- **`read_column_header_titles`** gained one condition, in the right place.
- **File sizes:** no source file is near 1,000 lines. `test_sample_sheet_workbook.py` went from 801 to 1,005 lines. The test round that runs at the same time has it at 991 so far.

</details>
