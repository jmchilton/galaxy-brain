Fix the checksum columns of import sheets - SHA columns work in rule-based import, and the second file of a pair is checked against its own checksum.

![The history after importing the same file twice, once with its real SHA256 checksum and once with a wrong one: the first dataset is green, the second is red](screenshots/rules_workbook_sha256_column_imported.png)

The same file twice, with its real `SHA256` and with a wrong one. Before, this sheet couldn't be imported at all.

Sequencing centers and archives send checksums with their files, and an import sheet has columns for them. But in 25.1 only `MD5` works, and not in every sheet.

Rule-based import turns a table of links into datasets or collections. A sample sheet makes a collection with extra columns for each sample.

| The sheet | Before | Now |
| --- | --- | --- |
| **Rule-based import** | | |
| A `SHA1` or `SHA256` column | ❌ "TypeError: Cannot read properties of undefined (reading 'jobs')" | ✅ checked |
| A `SHA512` column | ❌ ignored without a message | ✅ checked |
| A blank checksum cell | ❌ the file fails its check | ✅ that file isn't checked |
| Two links in a row, but one `MD5` column | ❌ both files get the same checksum, and at least one becomes an empty, green dataset | 🛑 refused before the import, with what to add |
| **Sample sheet of pairs** | | |
| Two `MD5` columns, one for each file | ❌ both files get the first checksum, and the second becomes an empty, green dataset | ✅ each file has its own |
| **Both** | | |
| A checksum in capitals, as PowerShell writes it | ❌ the right file fails | ✅ checked |
| An unknown column before the checksum: `URI,Notes,MD5` | ❌ the note is used as the checksum | ✅ the note is skipped |
| A CSV or TSV with five pairs of ENA links and their `MD5`s | ❌ can't be read: "Could not determine delimiter" | ✅ read |

***Some sheets that import today are refused now: rule-based import with two links in a row and one checksum column for both. Sample sheets are never refused for this.*** With `SHA512`, they import today without a check. With `MD5`, at least one of the two files fails, for deferred links only when Galaxy downloads it later. The refusal is a commit of its own, `8aa31ac96fb`, and reverts cleanly.

***Four commits are backports from 26.2. Without them, checksums are read from the wrong column, or the sheet can't be read.***

***Please merge this right after 🌿[collection_bad_checksum_25_1](https://github.com/jmchilton/galaxy/tree/collection_bad_checksum_25_1), with no release in between.*** In 25.1, a file in a collection that fails its checksum becomes an empty, green dataset. That happens with `MD5` already. With this PR alone it would happen with SHA checksums too, where the import stops today.

***SHA columns of sample sheets still have no effect in 25.1 with this PR alone.*** The form sends them, but the server drops them. That branch fixes it.

<details><summary>The message for one checksum beside two links</summary>

> The supplied workbook has rows with two URIs, so each kind of checksum needs two columns, one for each URI. Relevant headers are ['MD5']

It looks at the rows, not only at the headers. Sheets without checksums in those rows, or where every second link is empty, are still accepted. In a sample sheet, a single checksum column counts for the forward file, as before.

Columns are matched by their order, like the links, and not by a number or "Reverse" in the title.

</details>

<details><summary>Why it went wrong</summary>

- **SHA names:** the rule builder sent `SHA1` and `SHA256`, but the API only accepts `SHA-1` and `SHA-256`. For SHA512 it looked for a column type `hash_sha515`. The sample sheet had the right names, so both now use one table, `checksumColumns.ts`. The compiler checks it against the API schema.
- **Second checksum column:** the parser calls it `hash_md5_1`, but the sample sheet read `hash_md5` for both. The same was true of `Tag` columns. Now that the grid shows each its own cells, the tags of all of them are sent.
- **Unknown columns:** they were dropped from the headers, but not from the rows, so every cell after them moved by one.
- **Delimiter:** it was guessed from the first 1,024 characters, which usually end in the middle of a row. Long rows then look as if they had different numbers of cells. Checksums make rows long.
- **Capitals:** checksums are compared as text, and Galaxy's own are lowercase. They are now also stored in lowercase.

</details>

<details><summary>Commits from 26.2, and reading it by commit</summary>

The four commits picked from `release_26.2` also help sheets without checksums.

| Commits | What |
| --- | --- |
| `c4bdfd88b11` | Tests that pass before the fix |
| `1dadeee84e5`, `a7c5d1787bf` | Refactoring: one table of hash functions, one place that groups checksum columns |
| `3a966e2380d`, `125596ffff8` | **Rule builder:** SHA names and blank cells |
| `e67079817ad`, `f2995c6fc7d`, `8d7cfe9c09e` | **Sample sheet:** second checksum column, all tag columns, numbers in tag cells |
| `0e52ec6a9cc`, `47235871cf5`, `1290029e0cd`, `0a7816e0ca5` | **Picked from 26.2:** cells at their own positions, the delimiter from whole rows, and rows shorter than the header. From #25257 and #25538 |
| `52ced7f0f97` | Looks at 8,192 characters of a row at most to guess the delimiter. The pick looks at 65,536, and the work grows with the length |
| `2b07839e845` | **Checksums in capitals** |
| `8aa31ac96fb` | **The refusal** |
| `92f5f154f7d`, `c1b7de83fcb`, `928f34745fe`, `e74afd2f9d8` | Small corrections to tests, the screenshot and the sample sheet grid, made after the branch was pushed |

About 160 lines of code and 400 lines of tests.

</details>

## Merge Forward Advice

`release_26.0` and `release_26.1` only conflict in a few lines. From `release_26.2` on, about a dozen files conflict, mostly because the picked commits are there already, in a newer form. Keep the newer parsers, and add:

- the check for one checksum beside two links, after the rows are read in `parse`
- the limit of 8,192 characters, in `_sniff_sample`
- in `SampleSheetGrid.vue`, reading checksums and tags from their own column

The test "applies workbook metadata to the forward or reverse URL its column names" in `SampleSheetGrid.test.ts` has to change. Its row has the second checksum under a name that the parser never returns.

With `collection_bad_checksum_25_1` there is one conflict, in `data_fetch.py`. Take that branch's side and keep the step that makes checksums lowercase. Git doesn't point out that it would be lost.

## Risks

Risks are minimal - the API keeps its shape, and nothing has to be migrated to undo it (a two-way door).

<details><summary>Risk Details</summary>

- Without `collection_bad_checksum_25_1`, a wrong SHA checksum in a collection gives an empty, green dataset instead of stopping the import.
- Files that weren't checked before are checked now, so an import can fail where it seemed to work: `SHA512` columns in rule-based import, and the second file of pairs in sample sheets.
- A blank checksum cell means that the file isn't checked, and nothing says so. The sample sheet always did this.
- One kind of sheet that could be imported is refused, see above.
- Checksums in capitals are now accepted, and stored in lowercase, for all uploads through the fetch API, not only for sheets.
- It is a large change to put on a release branch, and four commits of it are backports.

</details>

<details><summary>Risk Review Advice</summary>

Please decide whether the refusal belongs in a release. At most one of the two files can match, so for `MD5` an early message replaces a later failure. But sheets with one `SHA512` column import today, unchecked.

In the code, look most closely at `_load_row_data` in `fetch/workbooks.py` and `sample_sheet_workbook.py`. Every sheet goes through them, with or without checksums.

</details>

## Context

The columns came with 🔀 #20288 (rule-based import) and 🔀 #19305 (sample sheets), both in 25.1. Includes commits from 🔀 #25257 and 🔀 #25538. On `dev`, 🔀 #25489 already makes the server use the SHA checksums of sample sheets. To be merged right after 🌿[collection_bad_checksum_25_1](https://github.com/jmchilton/galaxy/tree/collection_bad_checksum_25_1), which makes a collection fail if a file fails its checksum. The green "Data imported" above a failed dataset is the subject of 🌿[fetch_import_failures_26_2](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2). Alternatives kept on 🌿[..._alt_original_scope](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1_alt_original_scope) - no commits from 26.2, no capitals - and 🌿[..._alt_expansion_1](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1_alt_expansion_1) - longer text sheets often can't be read. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after two expansions. The commits from 26.2 could be a PR of their own.</summary>

The expansions added the commits from 26.2, checksums in capitals and all tag columns. The third evaluation would put the commits from 26.2 and the limit on the row length in a PR of their own, because they don't have to wait for `collection_bad_checksum_25_1`. It keeps the refusal. What it leaves out goes wrong in every release, such as blank lines in text sample sheets.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/import_checksum_columns_25_1/scope_evaluation/). Run via opus at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>One change in the third round: the sample sheet grid reads the cells of checksum and tag columns in one place instead of two.</summary>

Left as they are: the picks from 26.2, and a second copy of the hash names in `Landing/fetchModels.ts`, which `dev` has rewritten. The two tables should become one there. No file crosses 1,000 lines.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/import_checksum_columns_25_1/thermo_nuclear_review/). Run via opus at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>One test was dropped, because it passed without the change it was for.</summary>

The tests were run with parts of the branch undone. Without its server code, 11 Python tests fail. With the two client components of `release_25.1`, 7 of the 10 client tests fail, and the 3 baseline tests pass.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/import_checksum_columns_25_1/test_challenges_debrief/). Run via opus at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Eight findings, none changed: six go wrong without this PR too, and two are rare or intended.</summary>

- **New, but rare:** a text sheet can be misread if one of the first rows has a quoted cell with over 1,000 characters, a comma and a line break. The code is the same in 26.2.
- **Intended:** of two `Genome`, `Type`, `Name` or `Info` columns in a sample sheet, only the first counts, since a file has one of each.

It read the code and ran nothing.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/import_checksum_columns_25_1/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests and two refactorings come before the fixes.</summary>

A third refactoring, `e74afd2f9d8`, is the last commit, because pushed commits weren't rewritten.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/import_checksum_columns_25_1/baseline_refactor/). Run via opus at high effort.

</details>

### ⚠️ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>Five of six items pass. The first one passes once <code>collection_bad_checksum_25_1</code> is merged.</summary>

- [ ] What does the user see when it fails? Separate datasets turn red with the reason, and a refused sheet gets a message. In a collection, a wrong checksum shows nothing until `collection_bad_checksum_25_1` is merged.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check parsed rows, sent requests and error messages. One test of the delimiter sample is the exception.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `c4bdfd88b11` comes first and only adds tests.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/import_checksum_columns_25_1/pr_checklist/). Run via opus at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Python unit tests** of both parsers, the delimiter, the refusal, and checksums in capitals in the upload job and for deferred datasets.
- **Client unit tests** of the requests that the rule builder and the sample sheet send.
- **A browser test** that uploads the sheet from the picture above.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Save this as a `.csv` file:

   ```csv
   SHA256,URI,Name
   4c3da67e53824cb71bcbf93a7ec622efe4af67fe5cfc1c34ac6f9b7d06e21668,https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/4.bed,right checksum
   0000000000000000000000000000000000000000000000000000000000000000,https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/4.bed,wrong checksum
   ```

2. Open **Rule-based Data Import**, click the upload button beside the title, choose the file and click **Import**. The first dataset is green and the second is red.
3. Change the header to `List Identifier,SHA256,URI 1,URI 2`, with a name and two links in each row. The upload is refused, with what to add.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
