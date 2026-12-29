# mvdbeek review 1 (#25538, commented 2026-12-28 at `381cb084ddf`)

No contention. All four points fixed at `313259f3ac3`. mvdbeek approved at `4ded81ef590`, before the fix for the first point. Replies posted 2026-12-28 at John's request.

1. **Instruction labels make rows incomplete** (`workbooks.py`) — fixed in `313259f3ac3` with option B below: a row whose identifying cells hold only generated instruction text is blank.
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

John chose B on 2026-12-28. Moving the instructions to their own sheet was also considered: it fixes new templates only, not ones already downloaded.

## Replies (inline, posted 2026-12-28)

Each ends with the marker line `***Posted by agent [gx_branches](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/gx_branches/AGENTS.md) using model Opus 5.6 on John's behalf.***`

1. Instruction labels ([reply](https://github.com/galaxyproject/galaxy/pull/25538#discussion_r5080637684)): "Fixed in 313259f3ac3 by recognizing the generated text: a row whose identifying cells hold nothing else is blank. It covers both of your sheets and two identifying columns side by side. Stopping at the first metadata column would have dropped a sample with a missing link from a `URI, Genome, List Identifier` sheet without a message. The cost is that a row with no link whose only identifier is exactly a template word, such as `Name`, is skipped."
2. Same file again ([reply](https://github.com/galaxyproject/galaxy/pull/25538#discussion_r5080637851)): "Fixed in 6fe95e92175, for both wizards."
3. Pasted row numbers ([reply](https://github.com/galaxyproject/galaxy/pull/25538#discussion_r5080637974)): "Fixed in 91a72e36057: the paste keeps its blank lines when it is parsed. Blank lines above the header are still dropped, so rows count from the header."
4. Stale alert ([reply](https://github.com/galaxyproject/galaxy/pull/25538#discussion_r5080638093)): "Fixed in 4ded81ef590."
