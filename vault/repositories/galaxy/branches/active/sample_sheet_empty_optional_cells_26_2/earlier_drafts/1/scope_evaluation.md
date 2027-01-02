Run via Claude Opus 5.6 at the session's default effort.

**Recommendation: expand, by one small step.** In a text table, a row can end before its last columns. Read the optional cells that such a row lacks as empty cells. Today they skip the branch's rule. This is about three lines in `_match_rows_to_column_types`, plus tests. Keep everything else as implemented.

This is about `5b51132b33a`. I read the code and ran small tables through the parser of this branch and of `sample_sheet_table_headers_26_2` (row I). I ran rules of **Apply rules** on single values. I ran no test suites, server or browser.

| Scope | Verdict |
| --- | --- |
| [As implemented](#as-implemented) | Good. Fixes the whole issue |
| [Cells missing from short rows](#expand-cells-missing-from-short-rows) | **Recommended** |
| [Excel like text for plain text columns](#expand-excel-like-text-for-plain-text-columns) | John's choice. I would leave it out |
| [Defaults for empty cells of a table](#expand-defaults-for-empty-cells-of-a-table) | No |
| [Expressions the client can't read](#expand-expressions-the-client-cant-read) | No |
| [Apply rules with empty values](#expand-apply-rules-with-empty-values) | Separate branch |
| [Show that a column is optional](#expand-show-that-a-column-is-optional) | Separate branch |
| [Cells with only spaces elsewhere](#expand-cells-with-only-spaces-elsewhere) | No |
| [Accept empty text from the API](#expand-accept-empty-text-from-the-api) | No |
| [A simpler rule in the client](#contract-a-simpler-rule-in-the-client) | No |
| [Parser only](#contract-parser-only) | No |

## Questions for John

1. **Plain text columns:** should an empty cell of an Excel file be `""`, as from a text file? It is `null` today, and the branch keeps that. I would leave it, because it changes what is stored for sheets that work.
2. **Yes or no, left alone in a sheet of links:** it stays `false`. That says "no" for a sample nobody answered for. An empty cell of a table now gives `null`. I think `null` is right here too, but the decision can wait for row K.
3. **The server's check:** I agree that it stays strict. A client of the API can send `null`.

## Possible decompositions

The branch adds about 135 lines of code, 71 lines for the shared list of columns, and about 250 lines of tests. This only lists the options. I didn't build any of the parts.

### Option 1: server, then sheet

| Order | PR | Contains |
| --- | --- | --- |
| 1 | Empty cells of a text table | `accepts_empty_text`, `_column_value`, the shared list of columns, the parser tests, the browser test of a pasted table without the step that empties a cell |
| 2 | Cells left alone or emptied in the sheet | `emptyCells.ts`, `initialValue`, `parseSampleSheetValue`, the client tests, the browser test of a sheet of links, the step that empties a cell |

PR 1 fixes the main case. Until PR 2 lands, a column of allowed values that is left alone still stops the import.

### Option 2: refactorings first

| Order | PR | Contains |
| --- | --- | --- |
| 1 | No change of behavior | The baseline tests, one function for the value of a cell, a flat `initialValue` |
| 2 | The fix | The rest |

[baseline_refactor.md](baseline_refactor.md) has the details. PR 1 is small and has little value alone.

## As implemented

An empty cell of an optional column is `null` if the column doesn't accept `""`. This holds for text tables, for cells left alone in the sheet and for cells emptied there. Empty Excel cells are `null`, as before.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every ❌ in the table of the issue</li><li>The server asks its own check, so there is no second list of rules there</li><li>Both sides are tested with one list of columns</li><li>Valid values stay as they were, apart from cells with only spaces and expressions the client can't read</li></ul> | <ul><li>A cell missing from a short row doesn't follow the rule</li><li>Plain text is `""` from text and `null` from Excel</li><li>The client has a small copy of the validators</li></ul> |

<details><summary>Other places that I checked and that need nothing</summary>

- **Existing collections, remote files and pairs** start their cells with `initialValue`, so they have the fix.
- **The view of an existing sheet** shows `null` as an empty cell. In a yes or no column, `null` is a box that is neither on nor off. If the first sample is empty, the column shows the words true and false instead of boxes. Excel files have done both since before this branch.
- **The run form's summary of a sheet** leaves out `null` and `""`.
- **The Excel template** allows blank cells in every column with a check.
- **Landing requests** accept `null`. They refuse `""` in a number column when the request is made, with a reason.
- **The workflow editor** gives text columns the default `""`. The sheet now handles that, so the editor doesn't have to change, and workflows that are already saved work too.

</details>

## Expand: cells missing from short rows

**Recommended.** A row of a text table can end early, for example when an editor removed the tabs at the end of the line. Its missing optional cells would be read as empty cells: `""` where the column accepts it, otherwise `null`.

| Pros | Cons |
| --- | --- |
| <ul><li>One rule for every empty cell of a text table</li><li>Within one column, rows no longer differ by an invisible tab</li><li>Row I reads many more short rows, so this will become common</li><li>About three lines in a function that this branch already changes</li></ul> | <ul><li>Nothing is refused today because of it. It only changes `null` to `""`, in columns that accept `""`</li><li>On this branch alone, short rows are only read in longer tables, so the test needs one</li></ul> |

<details><summary>What happens now, and how to do it</summary>

The same column for plain text, in the last row of a table:

| Last row | Optional | Required |
| --- | --- | --- |
| `link ⇥ name ⇥` | `""` | `""`, accepted |
| `link ⇥ name` | No value is sent for the cell, so `null` is stored | `null`, refused |

- **When short rows are read:** with one short row, this branch refused tables of up to 9 samples with "Could not determine delimiter" and read tables of 10. Row I's branch read a table of 3.
- **Why `null` matters in plain text:** **Apply rules** stops on it (see [below](#expand-apply-rules-with-empty-values)), and **Sample sheet to tabular** has separate replacements for `null` and for empty text.
- **How:** before the values are read, set each missing optional column of a row to `""`. Excel rows always have all columns, so they don't change. I tried this on a table with 10 samples. Both spellings of the last row then gave the same value, for plain text, whole numbers and allowed values.
- **Required columns:** leave them out. A missing required cell is refused, and that is right. Filling it in would make a missing text acceptable and turn a missing yes or no into "no". Row K decides about those.
- **Why here and not in row I:** row I decides which cell belongs to which column. What an empty cell means is this branch's rule. Row I doesn't change this function.

</details>

## Expand: Excel like text for plain text columns

An empty Excel cell in an optional column that accepts `""` would become `""`, as from a text file. Then the kind of file would make no difference in any optional column.

| Pros | Cons |
| --- | --- |
| <ul><li>The simplest rule to explain</li><li>A cell emptied in an Excel sheet already becomes `""`, so one column can hold both</li><li>**Apply rules** would work on these columns</li><li>Two lines</li></ul> | <ul><li>Changes what is stored for sheets that work since 25.1</li><li>**Sample sheet to tabular** with "NA" for `null` would give an empty cell instead, with no message</li><li>The issue promises that nothing that works changes</li><li>#25540 left this difference on purpose</li></ul> |

If John wants it, this branch is the right place, as it is the same function.

## Expand: defaults for empty cells of a table

An empty cell of a table would take the default of its column, as a cell in a sheet of links does.

| Pros | Cons |
| --- | --- |
| <ul><li>Tables and links would start alike</li></ul> | <ul><li>A user could no longer say "no value" in a table</li><li>Changes the result for Excel files that work today</li><li>Neither the template nor the sheet tells the user what the default is</li></ul> |

It makes more sense for required columns, where an empty cell is refused anyway. That fits row K.

## Expand: expressions the client can't read

Some Python expressions, such as `(?i)^[a-z]*$`, can't be read by JavaScript. The sheet then stores `null` for an empty optional cell, where a text table gives `""`. The server could tell the client the answer.

| Pros | Cons |
| --- | --- |
| <ul><li>The same value in all cases</li><li>Row K needs the same answer for required columns</li></ul> | <ul><li>Both values are valid, so no import fails</li><li>Only workflows written as a file can have validators</li><li>Needs a new request or field, while stored column definitions refuse unknown fields</li></ul> |

If row K needs the real answer, it should ask the server there. More translation of expressions in the client isn't worth it. The code quality review says the same.

## Expand: Apply rules with empty values

In **Apply rules**, a column from a sample sheet can hold `null` or a number. Joining columns, matching an expression and filtering empty values then stop with an error.

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug, and easier to reach now: sheets with empty allowed values can be imported from text</li><li>A fix would help sheets from Excel too</li></ul> | <ul><li>Another feature, with its own code in Python and JavaScript</li><li>It is about numbers as much as about empty cells</li><li>Needs a decision: is a number text there?</li></ul> |

**A good separate branch.** I ran the Python side: `null` fails in all of these, and a number fails when it is matched or filtered. No record in galaxy-brain that I found covers it.

## Expand: show that a column is optional

Nothing in the sheet or the Excel template says which columns may stay empty. The template even says "ensure all the labeled columns are specified and correct".

| Pros | Cons |
| --- | --- |
| <ul><li>Users would learn that they may leave a cell empty</li><li>An open item in the tracking issue #20831</li></ul> | <ul><li>Needs design and wording, which would hold up a bug fix</li><li>The template's titles can't change, as row I compares them</li><li>Row I changes the same help text of the template</li></ul> |

It fits row K, which marks the cells that may not be empty.

## Expand: cells with only spaces elsewhere

A cell with only spaces counts as empty in the sheet's own optional columns. In the optional second link of a pair it is still taken as a link.

| Pros | Cons |
| --- | --- |
| <ul><li>That link is optional too</li></ul> | <ul><li>Rare</li><li>Links and extra columns such as the file type have their own rules</li></ul> |

Spaces typed into the sheet are also handled as before, on purpose. Reading them as empty let a sample be renamed to a space.

## Expand: accept empty text from the API

The server's check would take `""` for `null` in optional columns, for the API and landing requests too.

| Pros | Cons |
| --- | --- |
| <ul><li>Would help external sites that send sheets</li></ul> | <ul><li>A check would start to change values, in several places</li><li>The API can already send `null`</li><li>Today such a client gets a reason, and for landing requests at once</li></ul> |

The reason doesn't name the column or the sample. That belongs to row K's work on messages.

## Contract: a simpler rule in the client

The sheet would use `""` only for text columns without validators and allowed values, and `null` for all others. This removes about 40 lines.

| Pros | Cons |
| --- | --- |
| <ul><li>No copy of the validators</li><li>Never sends a value that the server refuses</li></ul> | <ul><li>Breaks the rule that was decided</li><li>Changes stored values for validators that accept `""`</li><li>Row K would need most of the code again</li></ul> |

## Contract: parser only

Only text tables would be fixed. The sheet would stay as it is.

| Pros | Cons |
| --- | --- |
| <ul><li>About a third of the code</li></ul> | <ul><li>Allowed values left alone in a sheet of links still stop the import</li><li>The editor's default `""` still breaks such columns</li><li>The problems of links in the issue stay open</li></ul> |

## When both branches are merged

Row I has the same helper under another name, `_is_empty_value`. A trial merge has conflicts in `sample_sheet_workbook.py`, `workbook_util.py` and the parser's tests. Whoever is second should keep one helper, and add a short table of two or three rows to the tests.
