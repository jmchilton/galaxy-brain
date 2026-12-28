# mvdbeek review 1 (#25538, commented 2026-12-28 at `381cb084ddf`)

No contention. Three of four points fixed at `4ded81ef590`; the first waits on John's design decision. Nothing posted on the PR yet.

1. **Instruction labels make rows incomplete** (`workbooks.py`) — reproduced, not fixed. Needs a decision, below.
2. **Same file chosen again is ignored** — fixed in `6fe95e92175`: `HiddenWorkbookUploadInput.browse()` clears the input first. Covers both wizards. Unit test only; not tried in a real browser on the branch.
3. **Row numbers too low for a pasted table** — fixed in `91a72e36057`: the TSV sent to the parser keeps blank lines. Blank lines above the header are still dropped, since the parser reads the header from line 1, so numbers count from the header.
4. **Workbook error stays when another source is picked** — fixed in `4ded81ef590`: `setSourceForm` clears it.

## Decision: instruction labels under an added identifying column

Generated workbooks carry instructions beside the data. An added column that lands on them and is an identifying one (`Collection Name`, `List Identifier`) turns leftover labels such as `> 1.` into "rows with values but no URI". `release_26.2` imports these sheets, so this is a regression from this PR.

Prototype results (scratch script, not committed):

| Sheet | This PR | A: identifying columns only up to the first metadata column | B: ignore Galaxy's own generated text |
| --- | --- | --- | --- |
| list + `Genome`, `Collection Name` | rejected | 2 rows | 2 rows |
| datasets + `Genome`, `List Identifier` | rejected | 2 rows | 2 rows |
| list + `Collection Name`, `Paired Identifier` side by side | rejected | rejected | 2 rows |
| list + unrecognized `Notes`, `Collection Name` | rejected | rejected | 2 rows |
| Hand-made `URI, Genome, List Identifier`, one link missing | rejected, correct | 1 row, sample silently dropped | rejected, correct |
| Hand-made `Genome, URI, List Identifier`, one link missing | rejected, correct | 1 row, sample silently dropped | rejected, correct |

- A is a few lines in `_identifying_column_indexes`. It brings the silent loss this PR fixes back for some column orders.
- B compares cells with the text `generate()` writes. The instruction wording is the same on 25.1 to 26.2. An incomplete row whose only identifying value equals a generated text (an identifier of exactly `Name`) would be skipped silently. It changes the row reader that `workbook_wide_sheets_26_2` rewrites, so that branch probably needs a small rebase.

Recommended: B, with tests beside `test_parse_generated_workbook_with_added_columns_over_instructions`.

The PR description's "Columns a user adds for extra metadata never make a row incomplete" is not true for these sheets until this is settled.
