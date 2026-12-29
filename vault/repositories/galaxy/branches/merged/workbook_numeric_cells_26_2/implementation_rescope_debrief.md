# Re-scope debrief

The first [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended a modest expansion with two additions. Both are implemented. The original scope is kept as `workbook_numeric_cells_26_2_alt_original_scope` at `ef5e3212105`; see [alts/original_scope.md](alts/original_scope.md).

## What was added

- **Typed sample sheet columns from Excel** (`01de80058b3`). Text in an Excel `int`, `float` or `boolean` column is converted as a text file's cell is: `"3"` gives 3 and `"TRUE"` gives true. A 1 or 0 in a boolean column is read as true or false. A boolean in a number column becomes text, so validation rejects it; it used to pass as 1.
- **Template formatting** (`ddc4699c877`). Generated fetch and sample sheet workbooks format their text columns as Text, so `001` typed into a template stays `001`. The format is a column style plus the prefilled and unlocked cells, and the sheet's used range does not grow.

## What changed during the re-scope

My first version made unrecognized boolean text strict for text files too. The [review](subagents/rescope_review.md) showed that an empty required boolean cell, `f`, `n` and `none` load as false today and would start failing at collection creation. I restored the text-file behavior exactly and kept the strict rule for Excel text only, where such text already failed.

The same review found the Text format missed prefilled and unlocked cells, which have their own style. Fixed.

## Coordination

The sibling's head `bbb2e889c9f` merges into `ddc4699c877` with no conflicts and 206 tests pass. One of my pushes in between (`a059898e153`) did conflict in two test import blocks, and I wrongly told the sibling session it was clean; it caught that, and `2b66b17aa19` removed the conflicting import.

## Open

- Whether Excel, LibreOffice and Google Sheets keep a column-level Text format for cells typed later is not checked. No spreadsheet program is on this host.
- Text files could read boolean cells strictly, as Excel text now does. That would turn silent false values into errors, and also break sheets that rely on a blank cell meaning false.
