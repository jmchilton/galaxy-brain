# Review of the scope expansion

Run via Claude Opus 5.6 at low effort.

**Verdict:** the parsers are right, and no sheet that worked before changed. What needs work is the text: both new messages can send a user the wrong way (1 to 3). Findings 5 to 7 are older bugs that the alert makes more visible.

Reviewed: `9a7ecd5bd2b` (the alert) and `f75bb56b6ef` (the errors).

## To fix in this branch

### 1. The error can tell the user to remove the wrong link (medium)

`_validate_collection_type` in `lib/galaxy/tools/fetch/workbooks.py` always names the last link column.

For `Report URL, FASTQ URL, Name` it says: `remove the column "FASTQ URL" to import single datasets`. Whoever does that imports the reports, without another error.

**Suggestion:** for two links, "Add one, or keep only the column with the links to your data to import single datasets." For a `Paired Identifier`, the current text is right.

A related small case: `URI, FASTQ URL, Paired Identifier` needs two rounds, as the first message doesn't mention `Paired Identifier`.

### 2. For an existing collection, the alert names a sheet that isn't there (medium)

With an existing collection as the source, the template has one sheet only. "Supplying Extra Metadata" is left out on purpose, because Galaxy uses no extra columns there. The alert still sends the user to it.

If the user then adds `Genome`, it is shown in the grid, isn't in the alert, and has no effect. The scope evaluation left the `Genome` column out, but not the wrong sentence.

**Suggestion:** allow no extra types when `prefix_columns_type` is `ModelObjects`. Then the alert lists every extra column and `Genome` leaves the grid. Show the second sentence only if the template has the sheet.

### 3. In the rule-based import, the help sheet doesn't have all the names (medium)

The alert says "The names it reads are in the "Supplying Extra Metadata" sheet". That sheet has only the 11 metadata types. `URI`, `List Identifier`, `Paired Identifier` and `Collection Name` are missing.

Those are the names that somebody needs whose `Sample ID` or `Paired Indicator` is ignored. The new line in the help sheet, "Columns with other names are ignored.", has the same gap.

**Suggestion:**

- Alert: "The names of metadata columns that it reads are in ...", and for this form also name the four others.
- Help sheet: "Other columns that you add are ignored."

### 4. The error for an unsupported type doesn't say what to change (low)

`Galaxy can't import a collection of type list:list:list from a workbook` lists types, but not the columns that led to it. The user wrote headers, not a type.

**Suggestion:** name the list identifier columns, and say that a sheet can have two, or one with optional pairs. The titles are in `log_entry.from_columns`.

## Older bugs next to the change

None of these comes from the two commits. They matter here because the alert suggests that columns it doesn't list are used. I found them by running the parser and reading the client, not in a browser.

### 5. Sample sheets drop `Group Tag`, `Name Tag` and repeated columns without a word (medium)

The help sheet offers `Group Tag` and `Name Tag`, the parser accepts them, and the grid shows them. But `attachExtraMetadata` in `SampleSheetGrid.vue` has no case for either, so the datasets don't get them. The alert doesn't list them.

Of `Tag` and `Tag 2`, only the first is used. The server sends `tags` and `tags_1`, and the grid reads `tags` for both.

### 6. Paired sample sheets with two hashes give the reverse file the forward file's hash (medium to high)

This has the same cause. For `MD5 1, MD5 2` the server sends `hash_md5: m1` and `hash_md5_1: m2`, and the grid reads `hash_md5` for both files. The reverse file is then checked against the wrong hash.

The existing test "applies workbook metadata to the forward or reverse URL its column names" hides it: its row has the second hash under `hash_md5`, which the server never sends.

**Suggestion for 5 and 6:** read `type` plus `type_index`, as `columnToRowKey` in `fetchWorkbooks.ts` does, and add the two tags. It's a bug fix of its own, so a separate issue or branch fits better.

### 7. A second sheet in the rule builder gets new rows and a new alert, but keeps the old rules (medium)

The upload icon in the header also works in the last step. `RuleCollectionBuilder` copies `initialMapping` once, when it is created. After a second sheet with another column order, the rows and the alert are from the second sheet and the column mapping is from the first.

**Suggestion:** give `RuleCollectionBuilder` a `:key` that changes with each upload.

### 8. A comma-separated export of the sample sheet template is refused (low)

"Could not determine delimiter", for every sample sheet template I tried, also on `release_26.2`. Tab-separated exports work, and so do all exports of the rule-based template.

## Minor

- **A workflow column called `dbkey` with an extra column `Genome`:** the alert lists `Genome` as ignored, and the sheet it points to lists `Genome` as read. Rare.
- **A column inserted before the workflow's own columns:** for `URI, Element identifier, Notes, condition`, the notes are read as `condition`, as before. The alert now says that `condition` isn't used. That's true, and a useful hint, but not the reason.
- **Commas in headers:** `Culture, final` looks like two columns in the alert. Quotes around each header would help.
- **A CSV file from Excel that starts with an ignored column** has an invisible character (a byte order mark) at the start of that title. It can't be seen in the alert.
- **The API for an existing collection's sheet,** `/api/dataset_collections/{hdca_id}/sample_sheet_workbook/parse`, never reports ignored columns. Its schema says that it can. The client doesn't use it.

## Checked and fine

- **Same results as before:** I compared 8,828 parses with `HEAD~2`: 6,572 are the same apart from the new log entries, and 2,256 were an `AssertionError` and are now an explained error. They cover templates of every type as Excel, comma, tab and semicolon files, blank headers, one and two hashes, optional pairs, and one to three list identifiers. None that worked is refused now, also compared with `release_26.2`.
- **Response models:** the new entry comes through FastAPI unchanged in both forms, and the other entries keep their type.
- **Blank and whitespace headers** aren't listed, and the column numbers are right, also in sample sheets.
- **Sample sheet form:** a second sheet replaces the alert together with the rows. If an existing collection's sheet doesn't match, the old rows and the old alert both stay.
- **Going back** in either wizard: the alert always belongs to the rows shown. A dismissed alert comes back when the step is opened again.
- **Tests:** 159 Python and 23 client tests pass. By reading, the new ones fail without the change. Two gaps: nothing tests two list identifiers with optional pairs, and only the browser test covers the alert in `BuildFileSetWizard.vue`.

Not run: servers, browser tests, type check and schema generation.
