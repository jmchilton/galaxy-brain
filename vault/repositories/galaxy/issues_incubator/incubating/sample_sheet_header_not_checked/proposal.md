# A sample sheet table with a missing or different header loses or swaps its samples' values without a message

When a sample sheet is made from a table, Galaxy doesn't notice that the header line is missing or has other columns, and stores samples that are incomplete or wrong.

A sample sheet is a collection with a table. Each row has the link to one sample's file, its identifier and values such as its condition.

**Uploaded tables can swap their values.** This workflow's sample sheet has the columns `Condition` and `Batch`, and the uploaded table has them the other way round:

| URI | Element identifier | Batch | Condition |
| --- | --- | --- | --- |
| `https://example.org/wt_1.txt` | wt_1 | monday | wt |
| `https://example.org/wt_2.txt` | wt_2 | friday | wt |
| `https://example.org/mut_1.txt` | mut_1 | monday | mut |

Galaxy stores this, and says "Sample sheet collection successfully created!":

| Element identifier | Condition | Batch |
| --- | --- | --- |
| wt_1 | ❌ monday | ❌ wt |
| wt_2 | ❌ friday | ❌ wt |
| mut_1 | ❌ monday | ❌ mut |

A workflow that compares conditions now compares the days. The same table pasted into the form is refused, with a good message: 'Column 3 of the header row is "Batch", expected "Condition".'

**Without the header line, samples or values are lost.** What is lost depends on how the table gets into the form:

| The same table, in the right order | Without its header line | With its header line |
| --- | --- | --- |
| Uploaded, as text or Excel | ❌ **The first sample is missing** | ✅ if the columns are right |
| **Pasted Table** | ❌ **All conditions and batches are empty** | ✅ |
| **Dataset As Table** | ❌ **All conditions and batches are empty** | ❌ The same, and the header becomes a sample called "Element identifier" |

None of these gives a message. The form for pasted tables shows the header it can read, but doesn't say that values are left out without it. Required columns don't help: in the last two rows, empty text is accepted and a required whole number becomes `0`, so replicates 1, 2 and 1 are stored as 0, 0 and 0. The run form then shows a green tick.

This can happen with Galaxy's own template too. It is enough to move a column in the spreadsheet, or to change the order of the columns in the workflow after the template was downloaded.

**To reproduce,** run a workflow with a sample sheet input that has two text columns, `Condition` and `Batch`. Click **Create**, then "Already have a completed workbook? Upload it here.", and choose this table as a `.tsv` file, with tabs between the columns. The sheet shows the batch under **Condition**.

```
URI	Element identifier	Batch	Condition
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/1.bed	wt_1	monday	wt
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/2.bed	mut_1	friday	mut
```

Without its first line, the same file gives a sheet with only `mut_1`.

<details><summary>Why it happens</summary>

- **Uploaded tables.** `_load_row_data` in `lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py` gives the cells their meaning by position, and `read_data_rows` skips the first line. Nothing compares that line with the sheet's columns. Only the headers to the right of them are read.
- **Pasted tables.** If the first cell isn't a link, `checkPastedHeader` in `client/src/components/Collections/wizard/pastedSampleSheet.ts` compares the header and sends the table to the same parser. If it is a link, the rows go to `uriRow` in `SampleSheetGrid.vue`, which takes the link and the identifier and fills the other columns with their defaults.
- **Dataset As Table** always goes to `uriRow`, with or without a header.
- **Pairs.** In a pasted table of pairs without a header, each cell is taken for a file and sent to the automatic pairing. The pairing step lists names and conditions as unmatched datasets. They are left out of the sheet, and the samples are named after their files. In a sheet that allows single files too (`sample_sheet:paired_or_unpaired`), unmatched cells become samples of their own (read, not run).

</details>

<details><summary>What was checked, and on which version</summary>

In a browser, with the samples of the first table, other links, and a third column: `Condition` and `Batch` are text, `Replicate` is a whole number, and all are required.

| Case | `release_26.2` (`6452a70cad8`) | `dev` (`f7bed96c7b2`) |
| --- | --- | --- |
| Uploaded text file, columns in another order | Imported: swapped values stored | The same |
| Uploaded text file, `Group` in place of `Condition` | Up to the sheet: accepted, values in the right columns | Not run |
| Uploaded text file, no header | Imported: two of three samples stored | The same |
| Pasted, no header | Imported: text empty, numbers 0 | The same |
| Pasted, columns in another order | Refused with a message | Not run |
| Pasted pairs, no header | Up to the sheet: text empty, numbers 0 | Not run |
| Dataset As Table, no header | Imported: text empty, numbers 0 | Not run |
| Dataset As Table, with header | Up to the sheet: the header is a row | The same |

The parser of uploaded tables was also run alone on 25.1, 26.0, 26.1, 26.2 and `dev`, with text and Excel files. Each version drops the first sample and swaps the columns. It also accepts a table without the `Condition` column, and then reads each value after it in the wrong column. The file under "To reproduce" was run through the parser of 26.2 only, with and without its first line.

For pasted tables and datasets, 25.1 to 26.1 have the same code without the check of the header, so the header of a pasted table of single files becomes a sample there as well. That was read, not run.

</details>

## Context

- Sample sheets and their upload are from 🔀 #19305 (25.1).
- 🔀 #25257 made pasted tables with a header work, and checks that header, in 26.2. It left tables without one as they were: "the header is the way to bring metadata in". This issue is about the missing message, and about uploaded tables, which didn't get the check.
- Related to 🔀 #25538, which made the same parser skip blank rows and refuse incomplete ones, where it used to drop everything from there on.

## Proposed Approach

Treat all three sources alike. Compare the header in the server's parser, with the rule and the message that pasted tables have. Read a table that starts with a link as one without a header: keep every row, and read its columns in the sheet's order.

<details><summary>Details</summary>

- **Header check:** move the comparison of `checkPastedHeader` to the parser, which answers with a 400 and the message. The names of the sheet's own columns have to match. Capitals and spaces around a name don't matter. The form already shows such errors for uploaded and pasted tables in 26.2. In 25.1 to 26.1 it only logs them for uploads, so a fix there needs that part of #25538 too.
- **Links and identifiers** can keep any title, as in pasted tables. So the check doesn't notice when the forward and reverse links are swapped.
- **No header:** if the first cell has `://` in it, start with the first row. The sheet then shows all values under their columns before anything is imported. A different order of the columns can only be seen there. Cells beyond the sheet's columns can't be identified without a header, so the form should say that they aren't used.
- **Pasted tables and datasets of single files** use the parser if they have a header or more cells than a link and an identifier. Lists of links work as they do now.
- **Pasted pairs** without a header use the parser if the cell in the identifier's place has text that isn't a link. Two columns of links, and rows with any number of links for automatic pairing, work as they do now.
- **Sheets for an existing collection** have no links, so only the header check applies, with its own wording. The parser of 26.2 swaps columns and drops the first line for these too. The form then leaves that sample out of the new sheet (read, not run). `parse_workbook_for_collection`, which has its own API route, needs the same check.

Tables that import correctly today under another title, such as `Group` for `Condition`, will be refused, in the form and in the API. The message says what to change. Galaxy's own template passes the check, and so do all tables in the parser's unit tests and API tests on 26.2.

</details>

## Alternative Approaches

Matching columns by name in any order would accept more tables, and refusing every table without a header would be stricter. Both are possible with the same check. We prefer the proposed rule because it is the one that pasted tables already have, and because a table without a header can be read completely.

<details><summary>Alternatives In Detail</summary>

### Alternative: Put columns in order by their names

<details><summary>Description</summary>

#### Details

If all names are there, the parser could take each value from the column with its name. The table above would then import correctly.

#### Why the proposed approach is preferred

It is friendlier, but it has to apply to pasted tables too, whose message now says "Columns must be in this order". Links and identifiers can have any title, so their order would still matter. It can be added later without refusing anything that the proposed check accepts.

</details>

### Alternative: Refuse a table without a header

<details><summary>Description</summary>

#### Details

Galaxy would ask for the header line whenever there are cells after the identifier.

#### Why the proposed approach is preferred

This is the safer choice: nothing is lost, and a different order of the columns is always reported. But it also refuses tables that are complete and in the right order, and the sheet shows the values under their column names before the import. If that is not enough protection, this alternative is a small change to the proposed approach.

</details>

### Alternative: Check uploaded tables in the browser

<details><summary>Description</summary>

#### Details

The form could apply `checkPastedHeader` to uploaded files as well.

#### Why the proposed approach is preferred

The browser doesn't read Excel files, and other clients of the API would still get swapped values.

</details>

</details>
