Run via Claude Opus 5.6 at the session's default effort.

**What was done:** the rescope debrief was corrected with both findings. The code was kept. The alternative in finding 1 wouldn't work, as the sheet uses `parse_workbook` for existing collections too, see the [scope evaluation](../scope_evaluation.md#contract-keep-defaults-for-an-existing-collection).

# Review of the rescope

Reviewed: `3b7337d6770`, "Read optional cells that a row of a text table lacks as empty", and how it works with the rest of the branch.

## Verdict

**Approve. The code needs no change.** I found no sheet that was imported before and is refused now. The commit changes one thing: a missing cell of an optional column that accepts `""` is `""` instead of `null`. The debrief leaves out two cases and has one sentence that is wrong for existing collections (findings 1 and 2).

## Findings

### 1. Sheets for an existing collection: the change can be reached, and the debrief is partly wrong

`sample_sheet_workbook.py`, lines 254-255, with `SampleSheetGrid.vue`, lines 112-116. Confidence: high about the behavior, medium that it matters.

The grid puts the parsed row over the defaults of the columns. A missing cell used to keep the default. Now the parser sends a value, so the default is lost.

| Cell missing from a row, existing collection | Before | Now |
| --- | --- | --- |
| Optional text, default `treated` | `treated` | `""` |
| Optional yes or no, no default | `false` | `null` |
| Required whole number | `0`, or its default | the same |

- **It can be reached.** Only dropping a file is limited to `.xlsx`. The file picker, `HiddenWorkbookUploadInput.vue` line 35, also takes `.tsv`, `.csv` and `.tabular`, for existing collections too.
- **Required cells:** the debrief says that a missing one is refused. For an existing collection it takes the default, before and now. So in one short row, required columns take their defaults and optional ones don't.

**Change:** correct the debrief, and name this in the PR text. I would keep the code: a cell that is written but empty already loses the default. To keep the old result instead, fill in the missing cells only in `parse_workbook`.

### 2. Files that lack whole columns change too

Same lines. Confidence: high.

The debrief speaks of a row that ends early. A file whose header and rows all stop before the optional columns is read the same way. It works in a table of any size, as all its lines are equally long. Text columns that aren't in the file are now `""` for every sample, and were `null`.

On this branch this may be the more common case, since a single short row is only read in longer tables. A pasted table can't have it, because the form refuses a short header.

**Change:** none in the code. Add the case to the debrief.

## What I checked

- **Base, the commit before, and head side by side:** 25,200 small sheets. TSV and CSV; single, paired, and paired or unpaired links; existing lists and lists of pairs; all pairs of the five column types, optional and required; for links, with no, one or two extra metadata columns; last row cut short, or filled up with empty cells or spaces. Each result went through `validate_row`. The defaults that the grid adds for existing collections are not part of this; finding 1 is from the code.
  - Accepted before and refused now: none.
  - Changed by the last commit: only missing cells, only `null` to `""`, only in optional text columns.
  - Changed by the whole branch: that, refused sheets that are now accepted, and cells with only spaces in optional columns.
- **Paired sheets:** an empty second link is as before. From the code, a missing one is too, as only the sheet's own columns are filled in.
- **Extra metadata columns:** links, identifiers and extra columns have the same values, and the same ones are missing.
- **Excel:** rows always have all columns, so the new lines do nothing there.
- **The parser's tests:** 162 passed. The new test fits the change, and its comment says why it needs 20 full rows.

I read the client's code but didn't run it. I started no server or browser.
