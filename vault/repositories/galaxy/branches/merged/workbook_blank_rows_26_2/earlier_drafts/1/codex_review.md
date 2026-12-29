Run via gpt-6.3-astra at none effort.

# Codex review debrief

Codex reviewed the diff at `0602af45566` and reported six findings. I acted on one: a `Name` column added to a collection workbook no longer counts as identifying. Two are trade-offs John should confirm, and three I did not act on.

Codex could not run git or tests in its sandbox on this host. The first run saw only the base, so I reran it with the diff pasted into the prompt. It read the surrounding code from GitHub at `release_26.2`.

## Acted on

- **`Name` over the instructions (confirmed).** `Name` was an identifying column, and it is also offered as extra metadata. Added in column D of a generated list workbook, it sat on the instruction labels and turned them into missing-URI errors. A dataset's name now identifies its row only when the workbook is not for a collection. The added-columns test uses `Name`, and the rejection test runs for both `List Identifier` and `Name`.

## For John to confirm

- **The blank-row cutoff drops rows silently.** A text or Excel sheet with one sample, more than 1000 blank rows and then another sample parses to one row with no message. This is intended. The cutoff can't tell real data far below from the formatted empty rows it exists for, without reading to the end.
- **Rows holding only added metadata are skipped silently.** A row with a genome and no URI or identifier is treated as blank. This is intended, and is what keeps instruction text under added columns from becoming errors.

## Not acted on

- **Blank CRLF line breaks delimiter sniffing.** Refuted by running it. CSV and TSV text with CRLF line ends and an empty line parse to the right rows.
- **Excel still loads every formatted cell before the cutoff applies.** True and unchanged from the base. `load_workbook` is outside this branch's row loops.
- **`_xlsx_base64` is duplicated in the two test files.** Two lines in different test trees.

## Details

<details>
<summary>Codex findings as reported</summary>

1. **P1, `workbook_util.py` `read_data_rows`.** The cumulative blank-row count makes `read_data_rows` stop without checking whether populated rows remain. Scenario: a TSV with a header, one dataset, 1,002 empty lines and another dataset parses to the first dataset only. A row missing its URI after the same gap escapes validation.
2. **P1, `fetch/workbooks.py` `IDENTIFYING_COLUMN_TYPES`.** Recognized metadata such as Genome, Info and hashes is excluded, and the sample sheet caller excludes every inferred extra column. Scenario: a TSV with headers URI, Name and Genome and a row holding only Genome is skipped instead of rejected.
3. **P1, `fetch/workbooks.py`.** `Name` is identifying but also offered as extra metadata. Scenario: generate a list workbook, add Genome in C1 and Name in D1, fill only row 2. D3 and D4 hold instruction labels, and parsing rejects those rows for missing URIs.
4. **P2, `workbook_util.py` CSV reader.** A standalone carriage return from an empty CRLF line could stop `Sniffer` from finding the delimiter in a short file.
5. **P2, `workbook_util.py` `load_workbook_from_base64`.** `load_workbook` runs with `read_only=False`, so styled trailing cells are built before `read_data_rows` sees a row.
6. **P3, test files.** Both test modules add an identical `_xlsx_base64`.

Coverage note from Codex: it reviewed the supplied diff and the `release_26.2` source through GitHub, and could not run tests.

</details>
