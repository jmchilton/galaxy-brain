Run via Claude Opus 5.6 at the session's default effort.

**Recommendation: as implemented.** The expansion was right, and nothing else makes the branch clearly better. Don't use the second expansion. The PR text should say that a cell missing from a text file no longer takes the default of its column in a sheet for an existing collection.

This is about `923b9c7cd6e`. I read the code and ran small tables through the parser of this branch, of the version before the expansion, and of `sample_sheet_table_headers_26_2` (row I). I ran no test suites, server or browser. The [first evaluation](earlier_drafts/1/scope_evaluation.md) has more detail on the scopes that were already considered there.

| Scope | Verdict |
| --- | --- |
| [As implemented](#as-implemented) | **Recommended** |
| [Keep defaults for an existing collection](#contract-keep-defaults-for-an-existing-collection) | No |
| [Original scope](#contract-original-scope) | No |
| [Defaults for empty cells of a table](#expand-defaults-for-empty-cells-of-a-table) | No |
| [Missing required cells](#expand-missing-required-cells) | No, fits row K |
| [Excel like text for plain text columns](#expand-excel-like-text-for-plain-text-columns) | John's choice. I would leave it out |
| [A 1 in a yes or no column](#expand-a-1-in-a-yes-or-no-column) | Separate branch |
| [Apply rules with empty values](#expand-apply-rules-with-empty-values) | Separate branch |
| [Smaller ideas](#smaller-ideas) | No |

## Questions for John

1. **Plain text columns:** should an empty cell of an Excel file be `""`, as from a text file? It is `null` today, and the branch keeps that. I would leave it.
2. **Yes or no, left alone in a sheet of links:** it stays `false`, which says "no" for a sample nobody answered for. I think `null` is right, but it can wait for row K.
3. **The server's check** stays strict. I agree, as a client of the API can send `null`.

## Possible decompositions

The branch adds about 140 lines of code, 71 lines for the shared list of columns, and about 260 lines of tests. This only lists the options. I didn't build any of the parts.

### Option 1: server, then sheet

| Order | PR | Contains |
| --- | --- | --- |
| 1 | Empty and missing cells of a text table | `accepts_empty_text`, `_column_value`, the shared list of columns, the parser tests, the browser test of a pasted table without the step that empties a cell |
| 2 | Cells left alone or emptied in the sheet | `emptyCells.ts`, `initialValue`, `parseSampleSheetValue`, the client tests, the browser test of a sheet of links, the step that empties a cell |

PR 1 fixes the main case. Until PR 2 lands, a column of allowed values that is left alone still stops the import.

### Option 2: the issue, then short rows

| Order | PR | Contains |
| --- | --- | --- |
| 1 | The issue | The [original scope](alts/original_scope.md) |
| 2 | Cells missing from short rows | Three lines and one test |

PR 2 is very small. It could also land together with row I, or after it.

### Option 3: refactorings first

| Order | PR | Contains |
| --- | --- | --- |
| 1 | No change of behavior | The baseline tests, one function for the value of a cell, a flat `initialValue` |
| 2 | The fix | The rest |

PR 1 has little value alone.

## As implemented

An empty cell of an optional column is `null` if the column doesn't accept `""`. This holds for text tables, for cells left alone in the sheet and for cells emptied there. An optional cell that is missing because a row of a text table ends early is read as an empty cell. Empty Excel cells are `null`, as before.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every ❌ in the table of the issue</li><li>In a text table, an invisible tab at the end of a row makes no difference in optional columns</li><li>A missing cell is now empty everywhere: in new sheets and existing collections, from text and from Excel</li><li>Server and client are tested with one list of columns</li></ul> | <ul><li>For an existing collection, a missing text cell no longer takes the default</li><li>A missing plain text cell is now stored as `""`, and was `null`</li><li>Plain text is `""` from text and `null` from Excel</li><li>The client has a small copy of the validators</li></ul> |

<details><summary>Was the expansion right? The two cases from the review</summary>

The [review of the expansion](subagents/rescope_review.md) found two cases that the first evaluation missed. Neither changes the recommendation.

**1. Sheets for an existing collection.** The sheet puts the rows of the file over the defaults of the columns. Before, a missing cell of a text file left the default in place. The same optional column with the default `treated`:

| Cell | Before the expansion | Now |
| --- | --- | --- |
| Missing from a text file | `treated` | `""` |
| Written but empty in a text file | `""` | `""` |
| Missing or empty in an Excel file | `null` | `null` |
| Missing from a text file, new sheet from links | `null` | `""` |

- **The default was the exception.** Only one of the four cases had it. Nothing in the code or the issue suggests that it was meant.
- **It was easy to get wrong.** A tab at the end of the line decided between the default and no value.
- **Few users are affected.** Galaxy's template for an existing collection is an Excel file, and it has all columns. One needs a text file made by hand or by a script, an optional column with a default, and rows that end early.
- **It can be seen.** The sheet shows the cells before the collection is created.

It is still a change to something that worked, and the value is lost without a message. So it belongs in the PR text. That goes for optional yes or no columns too: a missing cell was `false` and is now `null`.

**2. Files without the optional columns.** If the header and all rows stop before an optional column, plain text in it is now `""` for every sample, where it was `null`. Both are valid. This case won't last: row I refuses such a file, for links and for existing collections, because its header row is too short. I ran it there. Only files of links without a header row can still have it.

**With row I,** a table of two rows with a short one is read, and on this branch it isn't. Row I alone leaves the missing cells out, so the rule of this branch is needed there.

</details>

<details><summary>Other places that need nothing</summary>

These are from the first evaluation, and the code hasn't changed there.

- **Existing collections, remote files and pairs** start their cells with `initialValue`, so they have the fix.
- **The view of an existing sheet** and **the run form's summary** can show `null`.
- **The Excel template** allows blank cells in every column with a check.
- **The workflow editor** gives text columns the default `""`. The sheet handles that, so saved workflows work too.

</details>

## Contract: keep defaults for an existing collection

Missing cells would only be filled in for sheets of links. For an existing collection, they would take the defaults again.

| Pros | Cons |
| --- | --- |
| <ul><li>Keeps what such files give today</li><li>A missing required cell takes its default there too</li></ul> | <ul><li>Two rules for the same file</li><li>A tab at the end of a line would decide about the default again</li><li>Excel files still wouldn't have the defaults</li><li>A special case in a function that has none</li></ul> |

The review suggests filling in the cells only in `parse_workbook`. **That would change nothing in the sheet.** The client uses `parse_workbook` for existing collections as well, with `prefix_columns_type: "ModelObjects"`. `parse_workbook_for_collection` is only behind an API endpoint that the client doesn't call. So the code would have to check for that type.

## Contract: original scope

The branch without the expansion. It is kept as [an alternative](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the whole issue</li><li>Missing cells stay as they are, also the defaults</li></ul> | <ul><li>Only three lines and a test less</li><li>In one text column, some samples have `""` and others `null`, depending on a tab that nobody sees</li><li>`null` stops some steps of **Apply rules**</li><li>Row I makes short rows common</li></ul> |

## Expand: defaults for empty cells of a table

An empty or missing cell of a table would take the default of its column, as a cell in a sheet of links does. That would also bring back the default from the case above, for all files.

| Pros | Cons |
| --- | --- |
| <ul><li>Tables and links would start alike</li><li>No default is lost</li></ul> | <ul><li>A user could no longer say "no value" in a table</li><li>Changes the result for Excel files that work today</li><li>Neither the template nor the sheet tells the user what the default is</li></ul> |

The prepared issue decides against it. It makes more sense for required columns, where an empty cell is refused anyway. That fits row K.

## Expand: missing required cells

A required cell that is missing from a text file would be read as an empty cell too.

| Pros | Cons |
| --- | --- |
| <ul><li>One rule for all columns</li></ul> | <ul><li>A missing text would become `""` and be accepted</li><li>A missing yes or no would become "no"</li><li>For an existing collection, a missing number would be refused and not take its default</li></ul> |

Row K decides what a required cell may be. Until then it is right to leave these alone.

## Expand: Excel like text for plain text columns

An empty Excel cell in an optional column that accepts `""` would become `""`, as from a text file.

| Pros | Cons |
| --- | --- |
| <ul><li>The simplest rule to explain</li><li>A cell emptied in an Excel sheet already becomes `""`, so one column can hold both</li><li>**Apply rules** would work on these columns</li><li>Two lines</li></ul> | <ul><li>Changes what is stored for Excel sheets that work since 25.1</li><li>**Sample sheet to tabular** with "NA" for `null` would give an empty cell instead, with no message</li><li>The prepared issue promises that nothing that works changes</li><li>#25540 left this difference on purpose</li></ul> |

The expansion made the same kind of change, from `null` to `""`, but for few files. There it ended a difference within one column. This one would change every Excel sheet with an empty optional text. If John wants it, this branch is the right place.

## Expand: a 1 in a yes or no column

In a text file, `1` is read as "no" in an optional yes or no column, and as "yes" in a required one. Excel files give "yes" for both.

| Pros | Cons |
| --- | --- |
| <ul><li>A wrong value is stored without a message</li><li>The code is next to the branch's</li></ul> | <ul><li>Not about empty cells</li><li>#25540 kept it on purpose, so that files that load keep loading</li><li>Needs a decision: other words, such as `maybe`, are "no" today, and Excel refuses them</li></ul> |

It deserves its own small branch, or a place in row K.

## Expand: Apply rules with empty values

In **Apply rules**, a column from a sample sheet can hold `null` or a number. Joining columns, matching an expression and filtering empty values can then stop with an error.

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug, and easier to reach now that text tables can give `null`</li><li>A fix would help sheets from Excel too</li></ul> | <ul><li>Another feature, with its own code in Python and JavaScript</li><li>It is about numbers as much as about empty cells</li></ul> |

**A good separate branch.** The expansion already avoids this for plain text from short rows.

## Smaller ideas

All are from the first evaluation, and I still agree with it.

| Scope | Pros | Cons |
| --- | --- | --- |
| **Expand: expressions the client can't read.** The server would tell the client whether `""` is accepted | <ul><li>`""` in all cases, as from a text table</li></ul> | <ul><li>`null` is valid too, so no import fails</li><li>Needs a new request or field</li></ul> |
| **Expand: show that a column is optional,** in the sheet and the template | <ul><li>Users would learn that a cell may stay empty</li></ul> | <ul><li>Needs design and wording</li><li>Row I compares the template's titles, and row K marks cells that may not be empty</li></ul> |
| **Expand: cells with only spaces elsewhere,** such as the optional second link of a pair | <ul><li>That link is optional too</li></ul> | <ul><li>Rare</li><li>Links have their own rules</li></ul> |
| **Expand: accept `""` from the API** for `null` | <ul><li>Helps sites that send sheets</li></ul> | <ul><li>A check would start to change values</li><li>They can already send `null`</li></ul> |
| **Contract: a simpler rule in the client,** with `null` for every column with a validator | <ul><li>About 40 lines less</li></ul> | <ul><li>Breaks the rule that `null` is only for columns that don't accept `""`</li></ul> |
| **Contract: parser only** | <ul><li>About a third of the code</li></ul> | <ul><li>Allowed values left alone in a sheet of links still stop the import</li></ul> |

## When both branches are merged

Row I changes the same files, so there will be conflicts. Whoever is second should:

- keep one helper for empty cells. Row I calls its own `_is_empty_value`
- add a short table of two or three rows to the tests, as a user would paste it
- use row I's helper for opening a pasted table in this branch's browser test
