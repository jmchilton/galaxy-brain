# Codex review

Run via gpt-6.2-sol at high effort, on the branch with its expanded scope. Codex couldn't run commands here. It got the diff and the files around it.

It had five findings. All are true, and none needed a change:

- **`FASTQ URL R1` isn't read,** because words stand on both sides of `URL`. It wasn't read before either, and the sheet is refused with a message. Reading terms in the middle would bring back headers such as `Sample URL status`.
- **Two list identifiers with an optional second link** still become `list:list:paired`. This was so before, and such sheets import if every pair is complete, so refusing them now would break them.
- **The endpoint for the sheet of an existing collection** doesn't report ignored columns. Galaxy's own client doesn't use it: it sends these sheets to the general endpoint, which does.
- **A dismissed alert stays away** if the next sheet has exactly the same ignored columns. This is on purpose, as the user has read it.
- **Headers to the right of an empty one in an Excel file** are neither read nor reported. This was so before. It needs a change to how the sheet is read, because templates hold instructions there.

The [earlier review](../1/codex_review.md) of the original scope led to one fix, for `ENA MD5 Sum`.

<details><summary>The full review</summary>

### Recognized terms are missed when words flank them (P1, correctness)

`lib/galaxy/model/dataset_collections/rule_target_columns.py:92`

Term matching checks only prefixes and suffixes. Even after removing the trailing number from `FASTQ URL R1`, the `R` token keeps `URL` in the middle. The TypeScript matcher has the same gap.

**Failure:** Upload a rule-based workbook with headers `Name` and `FASTQ URL R1` and a valid URL in the second column. Galaxy rejects the workbook for having no URI or URL column.

### An optional reverse URI bypasses unsupported collection validation (P1, correctness)

`lib/galaxy/tools/fetch/workbooks.py:260`

The existing inference function recognizes an optional second URI on the original headers. `parse` validates the type after splitting, when the optional URI header has been replaced by a required `paired_identifier`. The validator therefore sees a supported type.

**Failure:** Upload a workbook with `URI 1 (Forward)`, `URI 2 (Optional/Reverse)`, `Outer List Identifier`, and `Inner List Identifier`. A row with a blank reverse URI is returned as two rows in a `list:list:paired` workbook, including a reverse row with no URI. The unsupported `list:list:paired_or_unpaired` workbook should be refused.

### The existing-collection sample-sheet endpoint omits ignored columns (P2, reuse)

`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:356`

`parse_workbook_for_collection` bypasses `_read_extra_column_headers`, which already implements ignored-column logging for model objects in the general parser. The collection API's response builder also resets `parse_log` to an empty list, so sharing the header reader alone would still drop the entries. [Collection response builder](https://github.com/galaxyproject/galaxy/blob/release_26.2/lib/galaxy/webapps/galaxy/services/dataset_collections.py#L417-L422)

**Failure:** Send a workbook with headers `Element Identifier`, `condition`, and `Notes` to `/api/dataset_collections/{hdca_id}/sample_sheet_workbook/parse`, with `condition` as the only workflow column. The endpoint discards `Notes` and returns an empty `parse_log`.

### A dismissed warning stays hidden for a new workbook with the same ignored headers (P2, correctness)

`client/src/components/Collections/wizard/IgnoredColumnsAlert.vue:20`

The alert key is the joined header text. A new upload with the same text keeps the dismissed `GAlert` instance and its local visibility state. [GAlert dismissal handling](https://github.com/galaxyproject/galaxy/blob/release_26.2/client/packages/ui/src/components/GAlert.vue#L163-L171)

**Failure:** Upload a sample sheet with an ignored `Notes` column and dismiss the alert. Drop a second workbook with different rows and the same `Notes` header. The grid loads the new rows without displaying the ignored-column warning.

### A blank Excel header hides every header to its right (P2, correctness)

`lib/galaxy/model/dataset_collections/workbook_util.py:508`

Both importers rely on `workbook.column_titles()` for ignored-column reporting. The Excel implementation stops at the first empty header, so the parser never sees later named columns. The TSV implementation keeps those positions. [Excel header reader](https://github.com/galaxyproject/galaxy/blob/release_26.2/lib/galaxy/model/dataset_collections/workbook_util.py#L502-L512)

**Failure:** Upload an XLSX rule-based workbook with headers `URI`, `Name`, a blank cell, `Notes`, and `Genome`, and a data row with `hg38` in the final column. Galaxy neither reports `Notes` nor applies `hg38`.

</details>
