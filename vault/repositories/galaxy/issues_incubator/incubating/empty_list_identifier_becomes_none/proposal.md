# Rule-based import puts samples without a list identifier into a list called "None"

When a row's list identifier is empty, Rule-based Data Import gives no message and imports the row under the name `None`.

Merging the group cells in Excel is enough to get there, because only the first cell of a merged range has a value:

| Outer List Identifier | Inner List Identifier | URI |
| --- | --- | --- |
| treated *(merged over two rows)* | s1 | `https://example.org/s1.txt` |
| | s2 | `https://example.org/s2.txt` |
| control *(merged over two rows)* | s3 | `https://example.org/s3.txt` |
| | s4 | `https://example.org/s4.txt` |

| | treated | control | None |
| --- | --- | --- | --- |
| What the sheet means | s1, s2 | s3, s4 | |
| What Galaxy imports | s1 | s3 | ❌ s2, s4 |

The collection is green, and **Import** was never disabled. A treated and a control sample are now in one group, and an analysis by group runs on the wrong groups.

A sheet that names the group only in its first row gives the same rows. So does a pasted table with empty cells, or a regular expression rule with "Allow regular expression unmatched." checked. In a flat list, one sample without an identifier is called `None`.

Galaxy stops only if two samples then get the same name in the same list, such as two without an identifier in a flat list. The message doesn't mention the empty cells: "Duplicate identifiers detected, collection identifiers must be unique."

The same form does ask for a missing collection name ("Name the collection.") and for a missing list identifier column. Since #25538 a row with an identifier but no link is refused too, with its row number.

<details><summary>Where None comes from</summary>

1. The workbook parser returns `null` for the empty cell, and the rule builder turns it into `""`.
2. `validIdentifierColumns` in `RuleCollectionBuilder.vue` checks that a column is mapped to the list identifier, not that its cells are filled in. `buildRequestElements` then nests all rows with `""` under one element.
3. `POST /api/tools/fetch` accepts the empty name.
4. `DatasetCollectionElement` is created with `element_identifier or str(element_index)`. The index isn't set yet at that point, so the identifier is `str(None)`.

This is the same in 25.1, 26.2 and `dev`.

</details>

## Context

- Related to 🔀 #25538, which refuses workbook rows that have an identifier but no link. This is the opposite case.
- Related to 🔀 #25489, which made the data landing table on `dev` refuse an empty identifier in a flat list ("Element identifiers can't be empty.").

## Proposed Approach

Check the identifier cells in the rule builder before the import, and disable **Import** with a message that names the rows, like the form's other checks.

<details><summary>Details</summary>

- Check the rows as they are after the rules, in the columns mapped to list identifiers. People can then still filter out such rows, or make the identifiers with rules.
- The table on the screen has no row numbers, and rules can reorder or split rows, so name a row by its link as well as its position.
- Treat a cell with only spaces as empty, as the workbook parser does for blank rows.
- Treat a missing cell as empty too. A pasted row with fewer cells than the others currently gets the identifier `undefined`.
- Show the message with the others in `validityErrorMessages`, and add the check to `validInput`, which controls the button.
- Don't block saving the rules of the Apply Rules tool, which uses the same form. Its table is only a preview there.

</details>

## Alternative Approaches

Stopping is preferred over guessing the group, because a wrong guess is as silent as the bug.

<details><summary>Alternatives In Detail</summary>

### Alternative: Give merged cells their group

The parser could copy the value of a merged cell to all its rows. That is what people mean by a merged cell, and it could be added later. It doesn't help with a group named only in its first row, with text files or with pasted tables, so the check is needed anyway.

### Alternative: Refuse the workbook when it is uploaded

This would cover only workbooks, and would refuse sheets whose identifiers are made with rules afterwards. Two tests in `test_fetch_workbooks.py` also expect a row with a link and no identifier to be read.

### Alternative: Refuse empty names on the server

`POST /api/tools/fetch` could refuse an empty element name in a collection, which would also protect API clients. It changes what the API accepts, so it fits `dev` better than a release. People using the form would still need a message that names the rows.

</details>
