# Codex review

Run via gpt-6.2-sol at high effort, on `1df373a8bd3`, after the scope expansion. Codex couldn't run commands here, because its sandbox doesn't start on this machine. It got the diff and the files around it. The [first round](earlier_drafts/1/codex_review.md) led to one change.

None of these eight findings led to a change.

Meant to be so:

- **Uploads with commas and short rows are refused if they start with a link, or if a row is longer than the header.** In both cases the commas may belong to a link or a name, and cutting those would be worse than a message. They were refused before too.
- **No note about the missing header row for pasted links with identifiers.** Such a table has no values that could be in the wrong column. It fills the sheet as it did before.

True, but left:

- **Changed columns with the same text** wouldn't read the table again. The form has no way to change a sheet's columns while it is open.
- **A tab inside the quoted first title of a file with commas** makes Galaxy split it at tabs, and refuse it with a message.
- **A line of only spaces inside a quoted cell** loses its spaces in a pasted table.
- **An empty title for the identifiers** is refused if the sheet has no own columns. See the [first review](subagents/initial_review.md).
- **An unused cell with the same text as Galaxy's own instructions** isn't mentioned. Without this exception, every table made from the template would get the warning.
- **The size limit counts characters for pasted tables and datasets, and bytes for uploads.** It's there to stop files that aren't sample sheets, so it needn't be exact.

<details><summary>The findings</summary>

**P1, correctness, certain: Delimiter fallback rejects ragged CSV and semicolon-separated uploads** (`lib/galaxy/model/dataset_collections/workbook_util.py:299`)

When sniffing fails because row widths differ, the fallback rejects any table whose first cell contains a URI. It also rejects a table with a header if a later row has a nonblank cell beyond the header width. Both checks can reject a file whose first line clearly identifies its delimiter.

Upload `https://example.org/a.fq,a,treated,1\nhttps://example.org/b.fq,b,control` for a sheet with Condition and Replicate. The parser returns 400 with `Could not determine delimiter` instead of retaining both samples. A CSV with the header `URI,Name,Condition,Replicate` and a later row with one extra populated cell hits the other rejection.

**P1, correctness, certain: Pasted and dataset tables with identifiers skip the headerless notice** (`client/src/components/Collections/wizard/sampleSheetTable.ts:69`)

A table containing only the URI and identifier columns uses the `rows` result. The grid only shows the notice when it receives a parsed workbook with `missing_header_row`, so this path gives users no confirmation of how their columns were read.

Paste `https://example.org/a.fq\tpatient A\nhttps://example.org/b.fq\tpatient B` or select a dataset with that content. Both samples appear in the grid, but the form never says it read the table without a header. Uploading the same TSV produces the notice.

**P1, correctness, certain: Changing the sheet columns leaves the previous parse result valid** (`client/src/components/Collections/wizard/useSampleSheetTable.ts:24`)

The watched table depends on the source text and collection type. Column definitions are read when a request starts, so a meaningful definition change leaves the existing workbook and its validation state in place.

Parse a table with `Condition` as its metadata header, then replace the wizard's column definitions with a required `Group` column while keeping the same collection type and text. The wizard still accepts the old parse result. Its rows hold `Condition`, so the `Group` cells appear empty and the header mismatch is never reported.

**P2, correctness, certain: A tab inside a quoted CSV title forces the TSV dialect** (`lib/galaxy/model/dataset_collections/workbook_util.py:294`)

The fallback splits the first line with a regex that ignores quotes. A tab inside the first quoted title then triggers the TSV fallback before the comma dialect is tried.

Upload a CSV with the header `"Link\taddress",Name,Condition` and the data row `https://example.org/a.fq,a,treated`. The first title is allowed to contain a tab. Galaxy reads the header as one field and returns 400 even though `Condition` is in the correct column.

**P2, correctness, certain: Reserializing TSV changes whitespace inside quoted cells** (`client/src/components/Collections/wizard/sampleSheetTable.ts:102`)

The client splits TSV into physical lines and reconstructs it before handing it to the existing quote-aware workbook reader. `rawToTable` converts whitespace-only lines to empty rows before the quote-handling regex runs, so it removes cell content that the server would preserve.

Paste a TSV with the header `URI\tName\tCondition` and a quoted Condition value of `first\n \nlast`. The pasted table reaches the server as `first\n\nlast` inside the quotes. Uploading the original TSV preserves the space.

**P2, correctness, certain: A blank identifier title is counted as a missing column** (`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:382`)

Header validation measures width using the last nonempty title. When the sheet has no custom columns, an empty title in the final identifier column makes a valid header look too short.

Upload `URI\t\nhttps://example.org/a.fq\ta` for a sample sheet with no custom columns. The header has two positions and the data supplies an identifier, but Galaxy returns 400 saying the header has one column and needs at least two.

**P2, correctness, certain: Extra cells that match template help text are silently dropped** (`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:413`)

The unused-cell check ignores any value matching the generated help text, regardless of its location or whether the input came from a generated workbook. That can suppress the warning for real data in an extra column.

For a sheet with Condition and Batch columns, import the headerless row `https://example.org/a.fq\ta\ttreated\tmonday\tCondition`. The fifth cell is discarded, but `has_unused_cells` is false because `Condition` also appears in the template help.

**P2, reuse, certain: The separate text encoder enforces the workbook byte limit in characters** (`client/src/components/Collections/wizard/sampleSheetTable.ts:116`)

The new path duplicates the upload size check and Base64 conversion. The upload path measures `File.size` in bytes, but the text path checks JavaScript string length before UTF-8 encoding. The two paths enforce different limits for the same content.

Select a dataset with a CSV header and 6,000 rows whose Condition cells each contain 1,024 copies of `é`. The text passes the 10 MB check and is sent to the parser even though its UTF-8 content exceeds 12 MB. Uploading the same bytes is rejected by the size check.

</details>
