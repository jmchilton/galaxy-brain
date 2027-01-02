# Codex review

Run via gpt-6.2-sol at high effort.

One of five findings needed a fix: a checksum column such as `ENA MD5 Sum` was no longer read, so a wrong checksum would have gone unnoticed. `MD5 sum` and `MD5 hash` now work with words before them, as they did, and so do the SHA ones.

Not done:

- **Workflow column called `dbkey_1`:** a second extra genome column replaces it. True, but the workflow editor refuses this name, and the sheet needs two genome columns as well.
- **`Primary URL (HTTPS)` isn't read,** because the term is in the middle. It wasn't read before either.
- **`Paired Identifier (nonoptional)`** is taken for an optional one. This was so before, and nobody is likely to write it.
- **The editor warns about workflow columns such as `Download URL`,** which sample sheets now handle. The message says that Galaxy uses such names for all data imports, which is still true for rule-based import. Left as it is.

Codex couldn't run commands here. It got the diff and the files around it, and read the rest on GitHub.

<details><summary>The full review</summary>

### A repeated extra metadata column can still overwrite a workflow column (P1, correctness)

`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:346`

The allowlist compares the base target type against required column names. `_load_row_data` writes each extra column using `ParsedColumn.name`, which adds a suffix for repeated targets. The collision check needs to use that same final row key.

**Failure:** A workflow defines a string column named `dbkey_1`. Upload a sample sheet with headers `URI`, `Element identifier`, `dbkey_1`, `Genome`, and `DB Key`, and values `custom`, `hg19`, and `hg38` in the last three columns. Both extras pass the `dbkey` allowlist check. The second receives the key `dbkey_1`, so the workflow gets `hg38` instead of `custom`.

### Qualifying a documented checksum header can silently disable verification (P1, compatibility)

`lib/galaxy/model/dataset_collections/rule_targets.yml:127`

The help sheet advertises `MD5-Sum`, but the matcher registers only `md5` and `hash md5` as terms. `MD5-Sum` alone still matches through its first words. With a qualifier before it, none of the candidate prefixes or suffixes matches. The old matcher explicitly recognized the `md5sum` suffix.

**Failure:** Import a rule-based workbook with `URI` and `ENA MD5 Sum` columns. The URL is mapped, but the checksum column is skipped, so an incorrect checksum no longer causes the import to fail.

### A recognized term is missed when it has qualifiers on both sides (P1, correctness)

`lib/galaxy/model/dataset_collections/rule_target_columns.py:89`

The term matcher checks only slices touching the start or end of the header. It misses a whole-word term surrounded by other words. The TypeScript copy has the same limitation.

**Failure:** Use `Primary URL (HTTPS)` as the sole link header in a rule-based workbook. The parser ignores the column and rejects the workbook because it found no URI or URL column.

### Pairing inference still treats `optional` as a substring (P2, reuse)

`lib/galaxy/model/dataset_collections/rule_target_columns.py:193`

The matcher uses `_column_title_words` to recognize `optional` as a whole word. The pairing helper bypasses that tokenizer and uses a substring check, so the two parts of the parser interpret the same header differently.

**Failure:** Import a rule-based workbook with `URI`, `List Identifier`, and `Paired Identifier (nonoptional)`. The matcher recognizes the paired identifier, but the helper finds `optional` inside `nonoptional` and infers `list:paired_or_unpaired` instead of `list:paired`.

### The workflow editor warns about headers that sample-sheet import deliberately ignores (P2, api-contract)

`client/src/components/Workflow/Editor/Forms/FormColumnDefinition.vue:30`

The editor warns for every match from the general workbook classifier. The sample-sheet parser now accepts only metadata targets as extras, so the warning uses a broader set of reserved names than the importer it serves.

**Failure:** Name a workflow-defined string column `Download URL`. The editor tells the author to choose a different name because Galaxy uses it automatically. The sample-sheet importer reads it as the workflow's string column and ignores it when it appears as an extra header.

</details>
