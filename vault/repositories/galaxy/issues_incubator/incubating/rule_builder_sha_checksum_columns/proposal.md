# Checksum columns in an import sheet are refused, ignored or used for the wrong file

Galaxy's import sheets can have a column with the checksum of each file, but most kinds of checksum column don't work.

| Checksum columns in the sheet | Rule-based import | Sample sheet |
| --- | --- | --- |
| `MD5` | ✅ checked | ✅ checked |
| `MD5` with a blank cell | ❌ **the file fails its check** | ✅ that file isn't checked |
| `SHA1` or `SHA256` | ❌ **the import stops with a JavaScript error** | works on `dev` only, see Context |
| `SHA512` | ❌ **ignored without a message** | works on `dev` only, see Context |
| Two links and two `MD5` columns | ✅ each file gets its own | ❌ **both files get the first checksum** |
| Two links and one `MD5` column | ❌ **both files get the same checksum**, so one of them fails its check | ⚠️ only the forward file is checked, even if the column is called `MD5 (Reverse)` |

These columns are an advertised feature. The workbook that Galaxy generates has a help sheet that lists them, with `SHA256` and `SHA512-Sum` among the example names, and the rule builder offers "Hash (SHA256)" as a column type, "used to verify that the file has not been corrupted during transfer".

**To reproduce** the first error, save this as a `.csv` file. The checksum is right.

```csv
List Identifier,URI,SHA256
sample1,https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/4.bed,4c3da67e53824cb71bcbf93a7ec622efe4af67fe5cfc1c34ac6f9b7d06e21668
```

Upload it through **Rule-based Data Import** > **Collections** > **External Workbook**, name the collection and click **Import**:

> Unknown error encountered: TypeError: Cannot read properties of undefined (reading 'jobs')

With the header `SHA512` and any text as the checksum, the request is sent without a checksum, and nothing says that the files weren't checked.

<details><summary>Why it happens</summary>

**SHA columns:** `_datasetFor` in `client/src/components/RuleCollectionBuilder.vue` has wrong names:

```js
{ key: "hash_md5", function: "MD5" },
{ key: "hash_sha1", function: "SHA1" },       // the API only accepts "SHA-1"
{ key: "hash_sha256", function: "SHA256" },   // the API only accepts "SHA-256"
{ key: "hash_sha515", function: "SHA512" },   // the column type is hash_sha512, and the API only accepts "SHA-512"
```

For SHA1 and SHA256, the server refuses the request with status 400 and "Input should be 'MD5', 'SHA-1', 'SHA-256' or 'SHA-512'". `fetchDatasetsToResponse` in `client/src/api/tools.ts` drops that error and returns no data, so the form fails on `response.jobs` instead of showing the message.

**Blank cells:** `_datasetFor` sends a blank cell as the checksum `""`, and the fetch job compares the file with it.

**Two checksum columns in a paired sample sheet:** the parser returns them as `hash_md5` and `hash_md5_1`. `SampleSheetGrid.vue` reads `row[extraColumn.type]`, which is `hash_md5` for both. The grid also shows the first checksum in both columns.

**One checksum column and two links:** `_split_paired_data_if_needed` in `lib/galaxy/tools/fetch/workbooks.py` makes two rows out of one. It gives each row its own checksum if there are two columns of a kind, and copies a single one to both. The words "Forward" and "Reverse" in the title of a checksum column are not read, here or in sample sheets.

</details>

<details><summary>What was checked, and on which version</summary>

- **SHA columns:** in the browser on 26.2.rc1 with a `SHA256` column. The client's request for all four columns, and the answer of the API's model to each name, with scripts on `release_25.1` (`a8120bf2f91`) and `dev` (`f7bed96c7b2`). The four names are the same in 26.0 to 26.2.
- **Blank cells:** the client's request on `dev`, and the job's comparison with `""` on `release_25.1` and `dev`, each with a script. Not tried in the browser.
- **Two links:** the parser with a script on `release_25.1` and `dev`; the function does the same in 26.0 to 26.2. The sample sheet's request with a unit test on `dev`; `attachExtraMetadata` does the same in 25.1 to 26.2. Not tried in the browser.

</details>

## Context

The columns came in 25.1, with 🔀 #20288 for rule-based import and 🔀 #19305 for sample sheets. Related to 🔀 #25489, only on `dev` (27.0): before it, the fetch API ignored `SHA-1`, `SHA-256` and `SHA-512` keys on a file, which is how a sample sheet sends them. So in 25.1 to 26.2, SHA columns of sample sheets have no effect either, and this issue doesn't cover that. The rule builder sends a `hashes` list, which these releases do check.

## Proposed Approach

Correct the names in the rule builder and skip blank cells there, read the second checksum column in the sample sheet, and refuse a sheet for rule-based import that has two links but only one checksum column of a kind. The refusal changes behavior and can be a separate PR; the rest are plain fixes.

<details><summary>Details</summary>

- **Rule builder:** use `hash_sha512`, and the names `SHA-1`, `SHA-256` and `SHA-512`. The component is plain JavaScript. With the list in a TypeScript file, typed with `FetchDatasetHash["hash_function"]` and `ParsedFetchWorkbookColumnType`, the compiler would have caught them.
- **Blank cells:** don't add a checksum for them, like the sample sheet. Otherwise someone who only has checksums for the forward files can't fill in the second column that the refusal asks for.
- **Sample sheet:** use the parser's name of a column, `type` or `type_1`, both for the grid's field and in `attachExtraMetadata`. The existing test "applies workbook metadata to the forward or reverse URL its column names" has to change with it: it passes today only because its row has the second checksum under `hash_md5`, which the parser never returns. With both checksums under the parser's names it fails on `dev`, and passes with this fix.
- **One checksum column for two links:** refuse it in `_validate_parsed_column_headers`, where too many link columns are refused, with a message such as "The sheet has two links in each row but only one MD5 column. Add a second one for the reverse files." Sample sheets with one column stay as they are, because refusing them would stop imports that work today.
- **Tests:** the four checksum types and a blank cell in the rule builder's request, two checksum columns in a paired sample sheet, and the refusal in `test_fetch_workbooks.py`.

</details>

## Alternative Approaches

The server could accept `SHA256` as another name for `SHA-256`, and a single checksum column could count for the forward file only. The first leaves SHA512 broken, and the second leaves files unchecked without saying so.

<details><summary>Alternatives In Detail</summary>

### Alternative: Accept the names without a hyphen in the API

<details><summary>Description</summary>

#### Details

`HASH_NAME_ALIAS` in `hash_util.py` already knows `SHA1`, `SHA256` and `SHA512`, so the model could translate them.

#### Why the proposed approach is preferred

It widens the API to make up for wrong names in the client, and doesn't help with `hash_sha515`.

</details>

### Alternative: Use a single checksum column for the forward file only

<details><summary>Description</summary>

#### Details

This is what the paired sample sheet does, so both imports would treat such a sheet the same.

#### Why the proposed approach is preferred

The reverse file isn't checked and nothing says so, and a column called `MD5 (Reverse)` would be used for the wrong file. Refusing costs almost nothing, because one checksum can't match two different files. Only deferred links aren't compared during the import, and there one file fails later, when Galaxy downloads it.

</details>

</details>
