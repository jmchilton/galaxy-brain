Fix import sheets whose own columns Galaxy takes for links, names, file types or genomes - a column such as `Download URL` or `Patient name` no longer changes what a sample sheet imports.

Galaxy's templates say that you can add columns to an import sheet. But Galaxy took any header that merely starts or ends with the letters of a name it knows: `Urine` starts with "uri", and `Genotype` ends with "type".

| Extra column | Before | Now |
| --- | --- | --- |
| `Download URL` in a sample sheet | ❌ **Galaxy imports the file behind that link** instead of the sample's own, and says "successfully created" | ✅ the sample's own file |
| `Patient name` in a sample sheet | ❌ **it replaces the sample's identifier.** Of two samples from one patient, only the last is kept, without a message | ✅ ignored |
| `Genome size` | ❌ **`3.1 Gb` becomes the genome build,** without a message | ✅ ignored |
| `Genotype`, `Sample type` | ❌ read as the file type, and the import stops | ✅ ignored |
| `Urine` in a rule-based import | ❌ each sample becomes a pair, with `yes` as its second link. Without a list identifier: "An internal server error occurred" | ✅ ignored |

Both import forms now also say which columns they don't use:

![A sample sheet with the message "Galaxy doesn't use these columns of the workbook: Download URL, List Identifier, Genotype, Genome size."](screenshots/workflow_run_sample_sheet_extra_columns.png)

**The rule:** a header has to be one of Galaxy's own names, and only names with a single meaning, such as `URL`, `MD5` or `List Identifier`, can have other words before or after them.

| Header | |
| --- | --- |
| `Name`, `Genome build`, `File type`, `url1`, `FASTQ URL`, `Checksum (MD5)`, `URI 2 (Optional/Reverse)` | Still read |
| `Urine`, `Genotype`, `Sample type`, `Genome size`, `Patient name`, `Barcode tag` | Ignored, because they are about something else |
| `File name`, `Tags (comma separated)`, `Genome (hg38)`, and words written together, such as `downloadurl` or `filemd5` | ⚠️ **Read today, and ignored from now on** |

***Only the reading of import sheets changes,*** also of a table with headers that is pasted into a sample sheet. Saved workflows and other uploads stay as they are.

***Some sheets that work today will lose a column.*** The last row of the table above shows what kinds. The form names each of these columns, and a shorter header, such as `Genome`, brings it back. Files aren't checked against a checksum column that is ignored. Spellings from Galaxy's own templates, help sheets, labels and tests that were read before still are.

***In a rule-based import, `Download URL` next to `URI` still makes pairs.*** Two columns of links are how a sheet describes pairs there, and the rule builder shows them before the import. Only sample sheets, which have their own link column, ignore a second one.

***A name column in a sample sheet still replaces the samples' identifiers.*** That is fixed in 🌿[sample_sheet_unique_identifiers_25_1](https://github.com/jmchilton/galaxy/tree/sample_sheet_unique_identifiers_25_1), which should be merged before this or in the same release. Until then, this PR adds to the problem: `Sample names` and `Dataset names` now count as names too, like `Sample name` and `Dataset name` already do.

Two kinds of columns still get lost without being named. With `Genome` and `Build` in one sheet, or two `Tag` columns in a sample sheet, only the first counts. In an Excel file, columns to the right of an empty header aren't read.

<details><summary>More fixes, so that the message is right and its advice works</summary>

- **`Group Tag` and `Name Tag` in a sample sheet** reach the datasets. Before, the form showed them, but the datasets didn't get the tags.
- **A second sheet uploaded in the last step of the rule-based import** is read by its own headers. Before, it was read with the columns of the first. This matters to anyone who reads the message, corrects a header and uploads again. Rules and a collection name that were already entered are discarded.
- **Pairs without a list identifier,** such as `Name`, `URI`, `Download URL`, are refused with an explanation instead of an error 500: "The workbook describes pairs ("URI", "Download URL"), but has no "List Identifier" column to name them." It also says what to change. Sheets for a type of collection that can't be imported, such as one with three list identifiers, get an explanation too.
- **A sheet without a column of links** is refused, as before. The error now lists the columns that Galaxy doesn't use, and says what to call the one with the links.

![A rule-based import that ignores Genotype, Urine and Genome size](screenshots/rule_builder_workbook_unrelated_columns.png)

</details>

<details><summary>More about which headers are read</summary>

- **The names are in `rule_targets.yml`,** for the server and the client. The rule exists in Python and, for the workflow editor, in TypeScript. `rule_target_column_specification.yml` tests both with the same headers.
- **What doesn't matter:** punctuation, plurals, a number at the end, and "optional". Capitals don't matter either, but one after a small letter starts a new word, so `fastqURL` is read.
- **Read now, but not before,** for example: `FASTQ URL 1`, `Publication URL 1`, `Sample names`, `Dataset names`, `Reference genome 2`.
- **Read as what they say:** `URL deferred 1` was an ordinary link, and `Name Tag 1` was the dataset's name.
- **Extra columns of a sample sheet** can only be names, genomes, file types, info, tags and checksums. One that would replace a column of the workflow, such as `Genome` when the workflow has a column `dbkey`, is ignored.
- **Sheets for a collection that exists already** have no extra columns. `Genome` was shown there, but did nothing.
- **The workflow editor** warns about column names that Galaxy reads itself. It no longer warns about `Genotype` or `Cell type`.

</details>

## Merge Forward Advice

This will conflict in `dev`, but only in the imports of `SampleSheetGrid.vue`, where both sides stay.

<details><summary>Together with one of these branches</summary>

The two for 25.1 conflict with `release_26.2` in most of the same files without this PR too.

- **[sample_sheet_unique_identifiers_25_1](https://github.com/jmchilton/galaxy/tree/sample_sheet_unique_identifiers_25_1):** the form there doesn't use name columns. Take `name` out of the allowed types in `_read_extra_column_headers`, so that the message names these columns.
- **[import_checksum_columns_25_1](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1):** each tag column has its own cell there. In `attachExtraMetadata`, its case for `tags` has to cover `group_tags` and `name_tag` too, with the prefixes from this PR. Either side alone loses something.
- **[fetch_import_failures_26_2](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2):** in `BuildFileSetWizard.test.ts`, keep the tests of both. Two more changes are needed where Git shows no conflict:
    - In `RuleCollectionBuilder.vue`, the line that reports `validInput` in `created` has to report `readyToCreate`, like the watcher there.
    - In `test_workflow_run.py`, the new sample sheet test uses `grid_cell(column_name=...)`, which is `cell(column_identifier=...)` there.

</details>

## Risks

People will write their sheets for the names that Galaxy reads, so names are easy to add later but hard to take away.

<details><summary>Risk Details</summary>

- Some headers that are read today will be ignored. The form says so, but a script that calls the API has to look at `parse_log`.
- `Sample name`, `Dataset name` and `Genome assembly` stay names. Taking them away later would change sheets again.
- The API that reads sheets has a new kind of entry in `parse_log`, for ignored columns. Nothing was removed from the schema.

</details>

<details><summary>Risk Review Advice</summary>

Please look at `column_titles` and `column_title_terms` in `rule_targets.yml`. They decide which headers are read. Is a name missing that people use, or is one there that means something else in a lab?

</details>

## Context

Builds on 🔀 #20288, which added import sheets, and on 🔀 #25257, which keeps the cells in their columns when Galaxy ignores one. The bug is in 25.1 too, but a backport needs that part first.

- Alternative kept on 🌿[workbook_header_words_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/workbook_header_words_26_2_alt_original_scope) - only the rule and the protected links, without the message and the other fixes.
- Alternative kept on 🌿[workbook_header_words_26_2_alt_expansion_1](https://github.com/jmchilton/galaxy/tree/workbook_header_words_26_2_alt_expansion_1) - with the message, but without the group and name tags and the fix for a second sheet.

Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after two expansions.</summary>

The first expansion added the message and the explained errors, the second the group and name tags and the second sheet. Each commit can be read alone, and the report says how to split the PR. Left for issues of their own: columns to the right of an empty header in Excel, which aren't read, and sample sheet templates saved with commas, which are refused.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_header_words_26_2/scope_evaluation/). Run via Claude Opus 5.6 at low effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Nothing blocks the branch.</summary>

One simplification is left for the merge with `fetch_import_failures_26_2`: the rule builder reports in two places whether it is ready, and one watcher could do both. The review also found an older bug that isn't fixed here: after uploading a sheet, going back and choosing another source still shows the sheet.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_header_words_26_2/thermo_nuclear_review/). Run via Claude Opus 5.6 at low effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>One client test repeated a browser test and was removed.</summary>

Of ten small mistakes made on purpose in the commits for the tags and the second sheet, the client tests find nine, and a browser test covers the tenth. The browser tests import a sample sheet with six extra columns and check the contents, names and tags of the datasets.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_header_words_26_2/test_challenges_debrief/). Run via Claude Opus 5.6 at low effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>One of five findings in the last round led to a change.</summary>

- **Fixed:** in `treated;day1`, the second tag lost its `group:`.
- **Later:** it also found that `Hash MD5 Sum for read 1` was no longer read. That was first left as it is, and is now fixed.
- **Not changed:** name columns in sample sheets, which the branch for unique identifiers fixes, and two rare sheets of pairs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_header_words_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>One small refactoring comes before the fixes.</summary>

It lists the metadata columns by type, so that sample sheets can use the list too. The baseline tests come first: the headers that Galaxy should keep reading, which pass with the old rule too.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_header_words_26_2/baseline_refactor/). Run via Claude Opus 5.6 at low effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass, including the three for workflows.</summary>

- [x] What does the user see when it fails? A red message with the reason if the sheet can't be read, and a list of the ignored columns if it can. Repeated columns and a few older cases give no message or an unclear one.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check how headers are read, the parsed rows, the messages, and what the form sends.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `3e411ded34b` has only tests and comes first.
- [x] Are the comments free of excess archeology? Yes, they describe the code as it is now.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? No saved workflow changes, but the same sheet can give another result when a workflow is run with a sample sheet.
- [x] Who hits this in practice and what is the evidence? People who add columns of their own to an import sheet; it was found while writing guides, and there is no report from a user.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, four simpler ones; each leaves wrong imports or silent losses.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/workbook_header_words_26_2/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Save this as a `.csv` file:

   ```csv
   List Identifier,URI,Genome,Urine,Genome size
   sample1,https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/4.bed,hg19,yes,3.1 Gb
   ```

2. Open **Rule-based Data Import** > **Collections** > **External Workbook**, click the upload area and choose the file. Dropping only works for `.xlsx` files.
3. The form says that it doesn't use `Urine` and `Genome size`, and the table has one row. Without the fix, it has two rows for `sample1`, one of them with `yes` as its link.

For a sample sheet, run a workflow that has one as input, click **Create**, and upload its template as `.xlsx` or `.tsv`, with an extra `Download URL` column after the workflow's own columns. Each dataset should have the content behind its own `URI`.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
