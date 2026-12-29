Run via claude-fable-5-2 at low effort.

**Recommendation: expand the scope, modestly, with two additions inside the row reading this branch owns.** First, stop the Excel reader at the last row that holds a value and remove the 1000-blank-row cutoff, so no data below a gap is dropped without a message. Second, record the rows that were skipped while holding added metadata in the parse log, so the one remaining silent skip is reported. Everything already on the branch stays and the target stays `release_26.2`. The other items the reviews raised are follow-ups (instructions on their own sheet, the vocabulary move, client display of the parse log) or a decision for John (a backport to 25.1-26.1).

## Possible Decompositions

The diff `fe84c387a65..39580f6766b` is 134 changed lines in three `lib` files and 253 lines of tests, in two commits. These are ways it could split; no split is recommended here.

**One PR.** The two commits as they are, baseline tests first.

**Baseline tests, then the fix.**

1. `3cd9cb02249` alone: tests for rows beside the instructions and for trailing blank rows. No `lib` change, passes on the base.
2. `39580f6766b`: `read_data_rows` in `workbook_util.py`, both `_load_row_data` call sites and their tests.

**By parser, three PRs.**

1. Baseline tests.
2. `read_data_rows`, `_is_empty_cell` and `_incomplete_rows_message` in `workbook_util.py`, the fetch `_load_row_data` call site, `IDENTIFYING_COLUMN_TYPES` and the fetch tests. This is the bug the plan reproduced.
3. The sample sheet `_load_row_data` call site and its tests, including the collection path. It depends on 2 for the helper. The plan found this half by reading the code only, and it also fixes the `IndexError` on an empty line.

**With the recommended additions.** The reader change touches `ExcelReadOnlyWorkbook.iter_rows` and removes the cutoff from `read_data_rows`; it could be its own commit after the fix, or a PR ahead of it, since it changes nothing on the base (the base stops at the first blank row). The parse log entry needs `read_data_rows` and both `parse` functions, so it goes with or after the fix.

## Scopes considered

### 1. As implemented

Both parsers read rows through one `read_data_rows`. A row with no identifying cell is skipped wherever it is, a row with an identifying value but no first URI or first column raises an error naming the rows, and reading stops once blank rows outnumber other rows by more than 1000.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers all three aims in the plan and both of its "watch for" items</li><li>One definition of blank and incomplete for both parsers</li><li>Also fixes the `IndexError` on an empty line in a text sample sheet</li><li>Merges cleanly with the sibling, checked repeatedly</li></ul> | <ul><li>Two silent drops remain: data after a long gap, and rows holding only added metadata</li><li>The plan's aim was that nothing is dropped silently; a reviewer will find both in the docstring</li><li>The cutoff is a guess (1000) standing in for a fact the Excel reader already has</li></ul> |

### 2. Stop the Excel reader at the last row holding a value, and remove the cutoff (recommended addition, review item a)

`ExcelReadOnlyWorkbook.iter_rows` yields rows only up to the last one with a value, read from the cells the workbook already holds, without creating cells for empty rows. `BLANK_ROW_ALLOWANCE` and its break go away, so every row with data is read.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the silent data loss both Codex and the initial debrief flagged</li><li>Removes a concept and a constant instead of adding a message about them</li><li>Measured once: with no cutoff, one formatted cell at row 1,048,576 costs 15 s and 450 MB to walk, and nothing with the bound</li><li>Text workbooks need no cutoff: their cost is linear in the upload size</li></ul> | <ul><li>Edits `iter_rows`, which the thermo review treated as off limits for the sibling merge; needs a message to the sibling first</li><li>Reads openpyxl's private `_cells`, or switches the load to read-only mode</li><li>The two cutoff tests are rewritten</li></ul> |

<details>
<summary>Details: the alternatives for the cutoff</summary>

Measured in the worktree's `.venv` on a two-row sheet with one more cell at row 1,048,576:

| Reader | Far cell is formatted, no value | Far cell holds a value |
| --- | --- | --- |
| `iter_rows` as on the branch, no cutoff | 15 s, 450 MB | not measured; the same walk |
| `load_workbook(read_only=True)` | 1.7 s, no growth | not measured |
| Bound at the last valued row from `_cells`, values read from `_cells` | instant | 4.6 s with memory tracing on, no growth |

These are single runs of a scratch script, not a benchmark.

- **Report the cutoff in the parse log.** Cheapest, but the client does not show the parse log anywhere (no reference to `parse_log` outside tests and the schema), so the wizard user still sees nothing. Not recommended on its own.
- **Raise when the cutoff trips.** Honest, but wrong for a text file that simply ends in many empty lines, and for an Excel sheet whose only far content is a formatted cell. It would need the bound above anyway to avoid false errors.
- **Read-only mode.** No private attribute, but `read_column_header_titles` calls `worksheet.cell` per header, which is slow in that mode and is a function the sibling edits. The workbook also has to be closed.
- **Bound from `_cells`.** The smallest change: the cells are already loaded, so finding the last valued row is free. Reading values from the same dict avoids openpyxl creating a cell for every empty position. If John would rather not touch a private attribute, keep the cutoff as a guard that raises, with the bound applied first so it only trips on real content far below the data.

Codex finding 5 (the load itself builds every styled cell) is unchanged by any of these and stays out of scope.

</details>

### 3. Record skipped metadata-only rows in the parse log (recommended addition, review item b)

`read_data_rows` also returns the row numbers it skipped that had a value in a non-identifying column, and both `parse` functions add one parse log entry listing them.

| Pros | Cons |
| --- | --- |
| <ul><li>A row with a genome or tag and no link is "other values but no link", which the plan says must not vanish silently</li><li>Keeps the tolerance for instruction text, which is why these rows are not errors</li><li>Both parsers already return a parse log; API users and tests can see it</li></ul> | <ul><li>Adds a log entry model to two response schemas, so the client schema is regenerated</li><li>Not visible in the wizard until the client shows the parse log</li><li>A generated workbook with two added columns will always log its instruction rows</li><li>`read_data_rows` returns two things instead of a list</li></ul> |

### 4. Recognise Galaxy's own instruction cells exactly (review item b)

Match the cells under added columns against the text Galaxy writes (`Instructions`, `> N.`, `Columns`, the wrapped lines) and treat any other metadata-only row as an error.

| Pros | Cons |
| --- | --- |
| <ul><li>A row with only a genome becomes an error, as the plan first suggested</li></ul> | <ul><li>Wrapped continuation lines are free text; matching them means keeping every instruction string of every release</li><li>Breaks on templates downloaded from an older or newer Galaxy</li><li>Turns a tolerated layout into a new source of errors on a release branch</li></ul> |

### 5. Move instructions to their own sheet in generated workbooks (review items b and c)

Generated workbooks put the instructions on a second sheet, as fetch workbooks already do for extra metadata help, so nothing sits beside the data.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the cause of both the silent skip and item c at the source</li><li>The parser could later treat every column alike</li></ul> | <ul><li>Changes what users see in every template; screenshots, the field guide and Selenium tests follow</li><li>Workbooks already downloaded keep the old layout, so the parser tolerance must stay regardless</li><li>It is generation code, where the sibling is adding Text formatting</li></ul> |

Better as a follow-up on `dev`.

### 6. Stop data rows picking up instruction text in added columns (review item c)

Pre-existing: a data row at row 3 or below with two or more added columns gets `> 1.` or an instruction line as its value in those columns.

| Pros | Cons |
| --- | --- |
| <ul><li>Wrong values reach the rule builder today, with no message</li><li>The branch's baseline tests already pin this layout</li></ul> | <ul><li>Fixing it on parse needs the exact recognition of scope 4, with the same fragility</li><li>Fixing it at the source is scope 5</li><li>It decides cell values, not which rows are read; closer to the sibling's ground than this branch's</li></ul> |

Not recommended here. It should be recorded as a known issue and fixed by scope 5.

### 7. Move `IDENTIFYING_COLUMN_TYPES` into the rule target vocabulary (review item d)

Declare which target types identify a dataset in `rule_target_models.py` or `rule_targets.yml` instead of a set in the fetch module.

| Pros | Cons |
| --- | --- |
| <ul><li>A new target type would have to say which kind it is</li><li>The right home for the fact</li></ul> | <ul><li>As a YAML attribute it changes the API schema</li><li>`name` identifies only outside collections, so the attribute is not a plain flag</li><li>No behavior change for users</li></ul> |

A plain move of the Python constant next to `RuleBuilderMappingTargetKey` is cheap and could ride along if John wants it; the YAML form is a `dev` follow-up.

### 8. Surface skipped rows and the incomplete-row error in the client (review item e)

Show the parse log in the upload wizards.

| Pros | Cons |
| --- | --- |
| <ul><li>Would make scope 3 visible to wizard users</li><li>The log already carries useful entries nobody sees (inferred columns, delimiter)</li></ul> | <ul><li>The incomplete-row error needs nothing: both wizards already show the message from a failed parse</li><li>A new UI element in two wizards, with tests and screenshots, on a release branch</li><li>Skipped fully blank rows are not worth telling anyone about</li></ul> |

A client feature for `dev`, not part of this fix.

### 9. Port the fix to 25.1-26.1 (review item f)

Both `break` loops are on `release_25.1`, `release_26.0` and `release_26.1`. `workbook_util.py` is identical from 25.1 to 26.1, so `read_data_rows` drops in; the two call sites differ because 26.2 rewrote the loops to read columns by position.

| Pros | Cons |
| --- | --- |
| <ul><li>Silent data loss is serious, which by the stated preference pushes toward an older release</li><li>The helper is self-contained; only the two call sites need hand-porting</li></ul> | <ul><li>Rebasing this branch onto an older base conflicts on merge-forward, and breaks the base agreed with the sibling</li><li>Adds a new error to point releases</li><li>25.1 is at or near the one-year support line</li></ul> |

Not recommended as a change to this branch. If John wants it, it is a separate backport branch after this one lands.

### 10. Contract to skipping blank rows only

Drop the incomplete-row error and the cutoff; only skip blank rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest diff, no new error</li></ul> | <ul><li>The plan's fourth reproduction (identifier, no link) would still lose rows silently</li><li>Without the cutoff or scope 2, one formatted cell at the bottom of a sheet cost 15 s to walk in one measured run</li></ul> |

Not recommended.
