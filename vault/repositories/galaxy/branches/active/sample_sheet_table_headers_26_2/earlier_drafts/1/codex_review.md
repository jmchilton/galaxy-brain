# Codex review

Run via gpt-6.2-sol at high effort, on `14597e62299`. Codex couldn't run commands here, because its sandbox doesn't start on this machine. It got the diff and the files around it.

One of eight findings led to a change. **Comma-separated tables** from a dataset or a paste now go to the server's parser as they are, like uploads. The client splits tables only at tabs and spaces, so their header was refused as a single column. Without a header row, a table counts as comma-separated if every line has a cell for each of the sheet's columns. Otherwise it stays a list of links, because links can have commas too.

Refuted:

- **The client types lack `missing_header_row`.** They have it. I left the generated `schema.ts` out of what Codex got.

True, but not done:

- **Commas and the same number of tabs in every row.** Such a file is now split at the tabs. Before, a file with tabs and the same number of commas in every row was split at the commas. Commas inside the cells of a tab-separated file are far more common than the reverse.
- **An identifier with `://` in it**, such as `sample://a`, sends pasted pairs to automatic pairing. So it was before.
- **An empty title for the identifiers** is refused if the sheet has no own columns. See the [first review](../../subagents/initial_review.md).
- **An empty title for the identifiers in an Excel file** hides extra columns such as `info`, because Galaxy stops reading titles at the first empty cell. So it was before, and the samples and the sheet's own values are right.
- **An unused cell with the same text as Galaxy's own instructions**, such as `Condition`, isn't mentioned. Without this exception, every table made from the template would get the warning.
- **A pair without its second link** reaches the sheet, and the import fails there with a message. It's the same with a header row. Empty required values are another row of the findings table.

<details><summary>The findings</summary>

**P1, api-contract, likely: The grid reads a response field missing from the generated client types** (`client/src/components/Collections/sheet/SampleSheetGrid.vue:88`)

The server adds `missing_header_row` to `ParsedWorkbook`, and the grid reads it from the typed workbook response. The diff neither regenerates the API schema nor adds a client declaration for the field. The grid test casts its fixture to `InitialElements`, which does not verify that the response type declares the field.

Type-check the client with the checked-in generated API types. The grid's access to `initialElements.missing_header_row` fails because the workbook response type has no such property.

**P1, reuse, certain: The client rewrites valid CSV before the shared parser can read it** (`client/src/components/Collections/wizard/useSampleSheetTable.ts:36`)

`rawToTable` splits on tabs or whitespace, and `tableToBase64Tsv` serializes those pieces as TSV. The existing workbook parser already handles delimiters and quoted fields. Splitting and re-encoding the text on the client changes the input that reaches that parser.

Select a dataset containing `URI,Sample,Condition` followed by `https://example.org/a.fq,a,treated` for a sheet with a `Condition` column. The client turns each CSV record into a single tab-delimited cell plus padding. The server rejects the resulting one-column header. Uploading the same CSV directly preserves the three columns and succeeds.

**P1, correctness, certain: Tab-first sniffing mistakes tabs inside CSV fields for delimiters** (`lib/galaxy/model/dataset_collections/workbook_util.py:274`)

`Sniffer().sniff(sample, delimiters="\t")` can infer tabs from their consistent frequency inside comma-separated fields. Once it succeeds, the fallback never considers commas. Fetch workbooks also use this loader.

Import a fetch CSV with header `URI,Name,notes\ttext` and data row `https://example.org/a.fq,sample,run\tone`, where `\t` represents a literal tab. Comma parsing recognizes the `URI` and `Name` columns. The new tab-first pass instead turns `URI,Name,notes` into one title, and fetch rejects the file because it finds no URI column.

**P2, correctness, certain: A URI-like identifier sends paired sample metadata to auto-pairing** (`client/src/components/Collections/wizard/sampleSheetTable.ts:55`)

`hasMoreLinks` treats any third cell containing `://` as proof that the table is a list of files. It suppresses workbook parsing even when a fourth cell contains metadata. The wizard then flattens the identifier and metadata into the list of files to pair.

Paste a headerless paired row with a forward URI, a reverse URI, the identifier `sample://a`, and the `Condition` value `treated`. The wizard treats all four cells as file candidates and never loads `treated` into the `Condition` column.

**P2, correctness, certain: A blank identifier title triggers a false missing-column error** (`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:394`)

`_check_header_row` counts through the last nonblank title. When the last expected column is a freely titled prefix column, an empty title makes that column appear absent even when the input has the field.

Upload a two-column TSV with header `URI\t` and data row `https://example.org/a.fq\ta` for a sample sheet with no custom columns. The server returns a 400 saying the header has one column and expects two, even though the second column contains the identifier and its title is allowed to be blank.

**P2, reuse, certain: A blank prefix title hides extra Excel columns after header validation succeeds** (`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:427`)

Validation reads the first row by position with `first_row_cells`, while extra-column discovery uses `column_titles`, which stops at the first empty Excel cell. These two paths need the same positional header representation so an allowed blank title cannot truncate the header.

Upload an XLSX with header cells `URI`, blank, `Condition`, and `info`, followed by a row containing a URI, `a`, `treated`, and `run note`. The header passes validation and the sample loads, but the recognized `info` column and its value disappear. The equivalent TSV retains them.

**P2, correctness, certain: Extra cells matching template help text are discarded without a warning** (`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:413`)

`_read_missing_header_row` ignores every value matching a template instruction or column title regardless of its position or the input format. A real data cell can equal one of those strings.

Import a headerless TSV row containing a URI, `a`, `treated`, and `Condition` into a sheet whose only custom column is `Condition`. The parser drops the fourth cell but reports `has_unused_cells: false` because `Condition` also appears in the generated help.

**P2, correctness, certain: A headerless paired row with a blank reverse URI reaches an unimportable grid** (`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:382`)

The first-row URI check skips empty cells for both paired collection types. A `sample_sheet:paired` row requires a reverse URI, and the grid makes URI cells read-only and throws when building a paired row without one.

Paste a headerless row containing a forward URI, a blank reverse URI, the identifier `a`, and the `Condition` value `treated` into a `sample_sheet:paired` wizard. The parser accepts it and Next opens the grid. Import throws `Unpaired dataset discovered - cannot build collection`, and the missing URI cannot be entered in the grid.

</details>
