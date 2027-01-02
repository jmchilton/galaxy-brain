# Review of the first implementation

Most findings are fixed: the newly read `Paired Indicator` is out again, `DATASTORE filetype` and `Forward tag` are ignored, a few useful names were added, and an extra column can't replace a workflow's column of the same name either.

Not done:

- **Reading `Paired Indicator` properly** (finding 1): the rule builder's own label, but it broke sheets that work today. It needs changes to the parser for pairs, so it stays ignored, as before.
- **`File name` stays ignored** (4): a question for John. Galaxy uses the file name from the link anyway.
- **`Tags (comma separated)` and `Genome (hg38)`** (4) are now ignored. Accepting any text in brackets would also accept `Type (tissue)`.
- **Words written together, such as `downloadurl`** (4): ignored, as the rule wants whole words. If it is the only link, Galaxy says that it found none.
- **`URL status` and `MD5 of URI` are still links** (5), as before.
- **A test that the help sheet's examples are read** (8): the specification already has each of them.

<details><summary>The full review</summary>

**Reviewed commits:** up to `77302c0771b`

**Verdict:** the rule is sound and the two copies agree. Fix finding 1 before merging, because the newly read "Paired Indicator" breaks sheets that import today. Findings 2 to 4 are small changes to the word lists. The rest is optional.

I ran the old and new matcher and both workbook parsers on extracted trees. I read the rule builder and grid code but did not run them. I ran no browser, type check or existing test suite.

### Findings

### 1. "Paired Indicator" breaks sheets that work today (medium to high)
`lib/galaxy/model/dataset_collections/rule_targets.yml:21`, with effects in `lib/galaxy/tools/fetch/workbooks.py`

The header was ignored before. Results from `parse()`:

| Sheet | Before | Now |
| --- | --- | --- |
| `URI`, `Name`, `Paired Indicator` | datasets | bare `AssertionError` (the "internal server error" from the proposal) |
| `URI 1`, `URI 2`, `List Identifier`, `Optional Paired Indicator` | `list:paired` | columns contain both `paired_or_unpaired_identifier` (holding the cell) and the generated `paired_identifier` |
| `URI 1`, `URI 2`, `List Identifier`, `Paired Indicator` | `list:paired` | `paired_identifier` appears twice, both with type_index 0 |
| `URI`, `List Identifier`, `Paired Indicator` | flat `list` with repeated identifiers | `list:paired`, a real improvement |

- **Second row:** the server still says `list:paired`, but `collectionType` and `identifierColumns()` in `RuleCollectionBuilder.vue` append both types. From reading, the client would build `list:paired:paired_or_unpaired`.
- **Third row:** looks harmless. `mappingAsDict` keeps one of the two, so the user only sees a duplicate mapping.
- **Same defects with "Paired Identifier":** the parser already had them for that header (I ran the first row with it on the old code). This branch exposes them to a label the rule builder itself shows.

Suggested fix, keeping the header:
- In `_split_paired_data_if_needed`, drop any indicator column from the sheet when two link columns already define the pair.
- In `parse`, replace the `assert collection_type in [...]` with a `RequestParameterInvalidException` that says a List Identifier column is missing. This also fixes the 500 for a single-dataset sheet with a second link column, which remains (finding 5).

Otherwise, leave "paired indicator" out of this branch.

### 2. "DATASTORE filetype" is still read as the file type (medium)
`rule_targets.yml:161`, `column_title_terms: ["file type"]`

This is, from memory, a standard column of the SRA Run Selector export, with values such as `fastq,sra,run.zq`. I ran `URL, Run, Sample Name, ..., DATASTORE filetype, Assay Type`: `Assay Type` is now ignored, but `file_type` is still `fastq,sra,run.zq`. That is the failure the branch sets out to fix.

Fix: move "file type" to `column_titles`, and add `DATASTORE filetype` to the specification as null. None of the spellings that must be kept needs it as a term. `File type (extension)` would stop matching.

### 3. Position words make lab headers match, and two of them do nothing useful (medium)
`rule_target_columns.py:27`, `fetchWorkbooks.ts:88`

- `Forward tag`, `Reverse tag` and `Inner tag` are reduced to `tag`, so barcode sequences (`ACGT`) become dataset tags. These are ordinary metabarcoding headers. The specification says `Barcode tag` must be ignored, so this is inconsistent. `Forward name` and `Outer name` become dataset names. All were misread before too.
- "inner" and "outer" aren't needed: `Inner List Identifier` and `Outer List Identifier` match by their last two words without them.
- "forward" and "reverse" are only needed for terms such as `FASTQ URL (forward)`. `URI 1 (Forward)`, `URI 2 (Optional/Reverse)`, `MD5 Sum 1 (Forward)` and `forward_url` work without them.

Fix: remove "inner" and "outer". Strip only "optional" before the whole-title lookup, and "forward"/"reverse" only before the term lookup. Add `Forward tag` as null.

### 4. Useful headers that are now dropped (low to medium)
Read correctly before, ignored now, with no message to the user:
- **Most worth keeping:** `Tags (comma separated)`. `Group tags (comma separated)` still works, and the grid does split tags on commas.
- **Genome:** `Reference genome build`, `Genome build version`, `Genome assembly version`, `Ref genome`, `Genome (hg38)`, `Genome (UCSC)`.
- **File type:** `Galaxy datatype`, `Galaxy extension`, `Dataset type`.
- **Name:** `Name (Galaxy)`, `Name of dataset`, `File name`, `filename`. The specification drops `File name` on purpose, but in a sheet of single datasets it was a sensible name, so please confirm that choice.
- **Galaxy's own key:** `paired_or_unpaired_identifier` was read as `paired_identifier`, now nothing. The other identifier keys still work.
- **Run-together words:** `fastqurl`, `fileurl`, `downloadurl`, `forwardurl`, `URLForward`. If no other link column exists, the import stops with the clear "Failed to find any URI" message.

Fix: add a few titles ("reference genome build", "galaxy datatype"). Ignoring text in brackets for a second whole-title lookup would cover `Tags (comma separated)`, `Genome (hg38)` and `Name (Galaxy)`, but would also accept `Type (tissue)`. Listing titles is safer.

### 5. Misreads that remain because terms match at the beginning or end (low, for information)
All unchanged from before:
- `URL expires`, `URL status`, `URL size` and `URL type` are links.
- `MD5 of URI` and `MD5 hash of the URI` are links, although Galaxy's own help text uses that phrase for the checksum.
- `Extension (s)`, a PCR time in seconds, is a file type, because "(s)" is removed as a plural.
- In rule-based import, `URI` beside `Download URL`, `GEO URL` or `s3_uri` still makes every sample a pair. The PR text should not imply otherwise, since only sample sheets are protected.

Newly read links can have the same effect. `URI` + `FASTQ URL 1` was a `list` and is now `list:paired`. `URI` + `FASTQ URL 1` + `FASTQ URL 2` now gives "Too many URI/URL columns". Without `URI`, the two FASTQ columns now work where they failed before. I think that trade is right.

### 6. An extra column can still replace a workflow's own column (low, existing)
`sample_sheet_workbook.py`, `_load_row_data`

If the workflow's column is called `name`, `dbkey`, `info` or `tags`, an extra column of that type overwrites it. With a workflow column `dbkey` and an extra `Genome`, the row holds only the extra value. The editor shows an error for such names but still emits the change. A workflow column named `url` also overwrites the sample's link.

This is the same kind of loss as the third commit fixes. Either skip extra columns whose row key is already taken, in the same place as `allowed_types`, or record it as a follow-up.

### 7. `TERM_LENGTHS` and four terms can go (low, simplification)
`rule_target_columns.py:24`, `fetchWorkbooks.ts:86`, `rule_targets.yml`

- The YAML comment limits terms to three words, and nothing enforces it. A longer term such as "paired or unpaired identifier" would silently never match.
- I tried every ending and beginning, longest first, instead of fixed lengths. It gave the same result on all 450,176 headers I generated, so the constant and the restriction can go from both copies.
- Removing any one of `hash md5`, `hash sha1`, `hash sha256` or `hash sha512` fails no specification case. They only matter for headers such as `Hash MD5 Sum`, which the old list had and the specification doesn't. Add that case or drop the terms.

### 8. Tests (low)
- Removing "optional", "reverse", "inner" or "outer" from the position words fails no case. Add `Name (Optional)`, which needs "optional", and the null cases from findings 2 and 3.
- I checked every `label`, `columnHeader` and `example_column_names` entry against its own target. All the example names match. `Paired-end Indicator`, `Optional Paired-end Indicator` and `FTP Path` are labels that still aren't read. Either add them or don't say in the PR that the rule builder's labels are read.
- `example_column_names` (shown to users) and `column_titles` (accepted) can drift apart. One short test that every example name maps to its own target would guard that.

### 9. Comments (low)
- The `_column_title_words` docstring says a new word starts "from a Latin letter to another script". Accented Latin letters do it too: `Åtag` is split into `å` and `tag`. The case's text "the letters of 'tag' in 'Åtag' are not a word" is therefore wrong; it is ignored because "tag" must be the whole header.
- The comment in `_read_extra_column_headers` mentions links and identifiers. The filter also drops `collection_name`, `url_deferred` and paired indicators, so "only the metadata the help sheet lists" would be more exact.

### Checked and fine

- **Python and TypeScript agree.** I ran both on 450,176 headers, including Unicode, newlines and `constructor`. The 792 differences all contain characters this Python's Unicode tables don't know yet. The TypeScript was cut out of the commit and given the same YAML.
- **Specification:** all 143 cases pass in Python, with no duplicate headers.
- **Sample sheets, URI prefix (single and paired):** extra `Download URL`, `List Identifier`, `Collection Name`, `Deferred URL` and `Paired Indicator` columns no longer appear in `extra_columns` or the rows. The template's link and identifier survive, and `dbkey`, `hash_md5` and `name` still arrive.
- **ModelObjects prefix:** the identifier is no longer replaced. `parse_workbook_for_collection` never reads extra columns.
- **Pasted tables:** a table with a header goes through the same server parser, so it gets the fix. One without a header is read by position.
- **Grid:** `attachExtraMetadata` never used the dropped types, so nothing useful is lost. It reads only the first column of each type, except that checksums follow their type_index.
- **Name columns in sample sheets:** not worse in practice. `Patient name` and `Library Name` no longer count as names. `Sample name` still does, as before, and is left to the other branch. The only newly read name headers I found were variants such as `Sample names` and `Sample Name*`.
- **ENA, SRA and other exports:** `fastq_md5`, `Sample_Name`, `file_url` and `drs_uri` read as before. `library_name`, `scientific_name`, `AssemblyName`, `Center Name` and `Assay Type` are now rightly ignored. `Comment[FASTQ_URI]` and `comment[file uri]` are now links.
- **Place of the new keys:** `rule_targets.yml` is a good home. Both languages already load it (the client through a symlink), and it removes two hand-kept lists. `column_titles` and `column_title_terms` are close in name, but the header comment explains them well.
- **`allowed_types`:** a reasonable reuse of `column_titles_to_headers`. Filtering happens before type_index is counted, so numbering stays right.
- **Browser tests:** each covers something the unit tests can't, and the selector and helpers they use exist. I did not run them.

Nothing was written in the worktree or galaxy-brain. I removed `/var/tmp/F/review` and the second tree I made there, `/var/tmp/F/review_old`.


</details>
