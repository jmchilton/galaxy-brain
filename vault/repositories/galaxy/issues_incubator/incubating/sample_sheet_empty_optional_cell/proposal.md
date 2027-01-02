# A sample sheet from a text table can't be imported if a cell of an optional column is empty

If a sample sheet comes from a pasted table or a text file, one empty cell in an optional column can make the whole import fail.

A sample sheet is a collection with a table. Each row has the link to one sample's file, its identifier and values such as its condition. This one is for a ChIP-seq workflow. The column `Control` is optional, and names the sample that another one is compared with. The control itself has none:

| URI | Element identifier | Condition | Replicate | Control |
| --- | --- | --- | --- | --- |
| `https://example.org/SRR5680995.txt` | SRR5680995 | input | 1 | |
| `https://example.org/SRR5680996.txt` | SRR5680996 | H3K4me3 | 1 | SRR5680995 |
| `https://example.org/SRR5680997.txt` | SRR5680997 | H3K27me3 | 1 | SRR5680995 |

| The same table as | Result |
| --- | --- |
| Excel file | ✅ Imported, the control has no `Control` |
| Pasted table, `.tsv` or `.csv` file | ❌ Nothing is imported |

Galaxy doesn't say which cell is wrong, or that one is:

> Failed to create sample sheet collection for supplied input. Unknown error encountered while running your data import job, this could be a server issue or a problem with the upload definition..

**Most kinds of optional columns are affected.** One empty cell is enough:

| Optional column | Text file or pasted table | Excel file | Only links pasted, cell left alone in the sheet |
| --- | --- | --- | --- |
| Whole number, number | ❌ | ✅ | ✅ |
| Yes or no | ❌ | ✅ | ⚠️ Stored as "no", unless the workflow says "No default value" |
| Text with a list of allowed values | ❌ | ✅ | ❌ |
| Identifier of another sample | ❌ | ✅ | ✅ if the column was made in the workflow editor, ❌ if the workflow file gives no default |
| Text with a validator that refuses empty text | ❌ | ✅ | ❌ |
| Other text, also with suggestions | ✅ | ✅ | ✅ |

Validators can only be set in a workflow file, not in the workflow editor.

The sheet gives little warning. If the first sample has a number, it shows "Invalid Number" in the empty cells below, but **Import** can still be clicked. If the first sample has none, or the column holds text, the cells just look empty. A number typed into them makes the import work, but there may be none to type.

**To reproduce,** run a workflow with a sample sheet input that has two columns: `Replicate`, an optional whole number, and `Condition`, a text. Click **Create**, choose **Pasted Table** and click **Next**. Paste this table, which has two tabs after `mut_1`. Then click **Next** and **Import**.

```
URI	Element identifier	Replicate	Condition
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/1.bed	wt_1	1	wt
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/2.bed	mut_1		mut
```

<details><summary>Why it happens</summary>

An empty cell reaches the server as `null` or as an empty text, `""`. `validate_column_value` in `lib/galaxy/model/dataset_collections/types/sample_sheet_util.py` skips an optional column only for `null`. It takes `""` for a value, which isn't a number, an allowed value or the identifier of a sample.

| Where the cell comes from | Empty cell |
| --- | --- |
| Excel file | `null` |
| Text file or pasted table: `_match_rows_to_column_types` in `sample_sheet_workbook.py` leaves it as it is | `""` |
| Cell emptied in the sheet: `parseSampleSheetValue` in `useSampleSheetGrid.ts` | `null`, but `""` in a text column without a list of allowed values, also if a validator refuses it |
| Cell left alone in a sheet of links: `initialValue` in `workbooks.ts` | The column's default, also if that is `null`. If the workflow doesn't give one, it is `null` for numbers, `false` for yes or no, and `""` for the rest |

The last row also explains the ❌ for pasted links. The workflow editor gives each new text column the default `""`, so an optional column with a list of allowed values can't be left alone. For a column for identifiers it stores the default `null`, which works. In a workflow written as a file without `default_value`, such a column starts as `""`, which doesn't.

The check runs in the import job, after the downloads. Its message, such as "Failed to collect job outputs:  was not an integer as expected", is only in the details of the job. If the sheet is made from an existing collection, no job is needed. The form then shows the message itself, such as "was not in specified list of valid values as expected", without the row or column.

</details>

<details><summary>What was checked, and on which version</summary>

In a browser, on `release_26.2` (`11dcd0b704f`), with the links of small files. All columns are optional and have no default, unless the table says otherwise:

| Case | Result |
| --- | --- |
| The ChIP-seq table above, pasted | Refused |
| Whole number, one of two cells empty: pasted, and as `.tsv` file | Refused. With a number typed into the cell, imported |
| The same as Excel file | Imported |
| Whole number, all cells empty, pasted | Refused |
| Allowed values, one of two cells empty, pasted | Refused |
| Only links: whole number | Imported |
| Only links: yes or no | Imported, stored as `false` |
| Only links: allowed values, without a default and with the editor's `""` | Refused |
| Only links: identifier of another sample | Refused |
| An existing list, allowed values left alone | Refused, with the message of the check |
| The table to reproduce, pasted | Refused |

`POST /api/tools/fetch` and `POST /api/dataset_collections` refuse `""` and accept `null` in each of these kinds of columns, and accept both in columns for any text.

All kinds of columns in the table further up, the ChIP-seq table and the table to reproduce were also run through the parser and the server's check, as text and as Excel. For an empty cell, the result for each kind is the same on 25.1, 26.0, 26.1, 26.2 and `dev` (`a6a05e651e6`).

Before 26.2 this is about text files only. The values of a pasted table are read since #25257. Until then they were dropped.

For links only, the results for numbers with decimals, other text and text with a validator are from the code.

That a column for identifiers made in the workflow editor can be left alone is from the code, and from Galaxy's own browser test of the ChIP-seq example, which does it.

</details>

## Context

- Sample sheets and their upload are from 🔀 #19305 (25.1).
- A follow-up to 🔀 #25540, which made Excel and text files give the same values, but left this difference: "An empty cell in an optional `int`, `float` or `boolean` column of a text file is still rejected when the collection is created".
- 🔀 #25257 (26.2) sends pasted tables through the parser of text files, so they have the problem too.
- 🔀 #20830 fixed the default of optional numbers in the workflow editor. This is about the cells of the sheet.

## Proposed Approach

If an optional column doesn't accept `""`, read its empty cells as `null`, whatever file they come from, and start them as `null` in the sheet. Where `""` is valid today, as in a column for any text, keep it.

<details><summary>Details</summary>

- **Parser:** `_match_rows_to_column_types` decides this before it converts a cell. A cell with only spaces counts as empty, as it does in #25538. Today it is refused in most of these columns, becomes "no" in an optional yes or no column of a text file, and is stored as a space if a validator accepts that.
- **Validators:** some accept `""`, such as "at most 10 characters". Sheets with such a column can be imported today and store `""`, so a validator alone is no reason for `null`. The parser can ask `validate_column_value` whether `""` is valid. The same goes for a list of allowed values that contains `""`.
- **Sheet:** `initialValue` and `parseSampleSheetValue` use the same rule. So an optional text column with the default `""` starts as `null` if `""` isn't allowed. The sheet doesn't look at validators today, so it needs a small check for them.
- **Nothing that works today changes,** apart from cells with only spaces, and required columns stay as they are. A default isn't filled in for an empty cell of a table, as for Excel files today.
- **The server's check** stays strict. A client of the API that sends `""` for a number still gets an error.
- **Yes or no:** a cell left alone in a sheet of links stays "no" unless the workflow sets another default or "No default value". It should probably be empty too, but that changes what is stored, so it is better decided on its own.

</details>

## Alternative Approaches

The same could be done by the server's check or for all text columns too. We prefer the parser and the sheet, because they know that a cell was empty, and because tools may not expect `null` for a text.

<details><summary>Alternatives In Detail</summary>

### Alternative: Accept empty text on the server

<details><summary>Description</summary>

#### Details

`validate_row` could take `""` for `null` in optional columns. That would also help clients of the API.

#### Why the proposed approach is preferred

The function only checks values today. It would have to change them as well, or `""` would be stored in a column of numbers. The sheet would still show "Invalid Number".

</details>

### Alternative: Read every empty cell of an optional column as `null`

<details><summary>Description</summary>

#### Details

Text files and Excel files would then give the same result in text columns too.

#### Why the proposed approach is preferred

It changes sheets that can be imported today, and for the worse: in the **Apply rules** tool, rules that join a column with another, match it with a regular expression or filter out empty values stop with an error for `null`, but can handle `""`. Excel files have this problem today.

</details>

### Alternative: Ask for the missing value

<details><summary>Description</summary>

#### Details

The sheet could mark empty cells and refuse the import with a better message.

#### Why the proposed approach is preferred

That is right for required columns, and worth doing for them. An optional column may be empty.

</details>

</details>
