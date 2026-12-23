# Alt: original scope

`workbook_numeric_cells_26_2_alt_original_scope` at `ef5e3212105`, pushed to `jmchilton`. It is the branch as first hardened, before the [scope evaluation](../earlier_drafts/1/scope_evaluation.md) recommended expanding it.

It reads numbers, dates, booleans and durations in Excel text columns as text, in fetch workbooks, sample sheets and header cells, and gives text workbooks for an existing collection typed values.

It differs from the working branch by leaving out two things:

- **Typed sample sheet columns from Excel.** Text such as `"3"` or `"TRUE"` in an `int`, `float` or `boolean` column stays text and fails validation, and `TRUE` in an `int` column passes as 1. In text files, unrecognized boolean text still becomes false.
- **Template formatting.** Generated workbooks leave text columns in the General format, so `001` typed into a template is stored as 1.
