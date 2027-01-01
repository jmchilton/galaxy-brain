# Import sheets read columns such as `Urine` or `Genotype` as links, file types or genomes

In a sheet for rule-based import or a sample sheet, Galaxy takes a column for its own if the header merely begins or ends with the letters of a name it knows: `Urine` begins with "uri".

| Header | Read as | Rule-based import | Sample sheet, in a column added after the workflow's own |
| --- | --- | --- | --- |
| `Urine`, `Uric acid` | link | ❌ **each sample becomes a pair**, with the cell as one of its links. In a sheet of single datasets: "An internal server error occurred (500)" | ❌ **the cell replaces the sample's link**, and the import stops |
| `Download URL` beside the real link | link | ❌ the same | ❌ **Galaxy imports the other link**, without a message |
| `Sample type`, `Cell type`, `Genotype` | file type | ❌ **the import stops with a JavaScript error** | ❌ the same |
| `Genome size`, `Build date` | genome | ❌ **`3.1 Gb` becomes the genome build**, without a message | ❌ the same |
| `Patient name`, `Strain name` | name | ❌ each dataset is called after the patient. No effect in a collection | ❌ **the patient replaces the sample's identifier, and samples are lost**, without a message: of two samples from one patient, the collection keeps only the last. In a sheet of pairs, every pair is empty |
| `Organism`, `Condition`, `Volume of urine` | nothing | ✅ ignored | ✅ ignored |

Galaxy's templates say that columns can be added, and lab sheets often have such ones. A correct `Genome`, `File type` or `Name` column helps only if it is to the left of the misread one. The rule builder lists what each column was taken for, but nothing points to it. The sample sheet form doesn't say it at all.

**To reproduce,** save this as a `.csv` file:

```csv
List Identifier,URI,Urine
sample1,https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/4.bed,yes
```

Upload it through **Rule-based Data Import** > **Collections** > **External Workbook**. The table has two rows for `sample1`, one of them with `yes` as its link, and a paired indicator that isn't in the sheet. With `Genotype` instead of `Urine`, name the collection and click **Import**:

> Unknown error encountered: TypeError: Cannot read properties of undefined (reading 'jobs')

The workflow editor has the same rule, so it objects when a workflow's sample sheet has a column called `Genotype` or `Cell type`: "This looks too much a column Galaxy uses automatically for all data imports, please choose a different name."

<details><summary>Why it happens</summary>

`column_title_to_target_type` in `lib/galaxy/model/dataset_collections/rule_target_columns.py` takes spaces, round brackets, `-`, `_` and "optional" out of the header. If the rest isn't a known name, it takes the first known name that the rest starts or ends with, letter by letter. `uri`, `type`, `name`, `genome`, `build`, `info`, `tag` and `extension` are on the list. `columnTitleToTargetType` in `client/src/components/Collections/wizard/fetchWorkbooks.ts` is a copy for the workflow editor.

The same shortcut also misreads headers that are meant for Galaxy: `URL deferred 1` is a plain link, so the file is downloaded at once, and `Name Tag 1` is the dataset's name.

In a sample sheet, `_load_row_data` stores each extra column under its type, so a second `url` or `list_identifiers` overwrites the one from the template. A `name` column is stored separately, but `attachExtraMetadata` in `SampleSheetGrid.vue` then uses it in place of the sample's identifier, or of "forward" and "reverse" in a pair. Elements with the same name overwrite each other. A plain `Name` column, which the template's help sheet offers, does this too.

The JavaScript error hides the server's answer, such as "Requested extension 'wt' unknown, cannot upload dataset."

</details>

<details><summary>What was checked, and on which version</summary>

- **Headers and parsed rows:** both parsers, with a script on `release_25.1` (`41ee2dc2dd0`), `release_26.2` (`6452a70cad8`) and `dev` (`f7bed96c7b2`). All three read the headers the same way. On `dev`, the editor's copy gives the same result for all 124 headers tried.
- **What the forms send:** the functions of the rule builder and the sample sheet form, cut out of the `dev` client and run on the parsed rows.
- **What the server makes of a sample sheet:** the check of the request and the building of the collection, with a script on `release_26.2` and `dev`. This is where `yes` and `wt` are refused, `3.1 Gb` is accepted, and samples are lost.
- **In the browser, on 26.2.rc1:** `Urine` in a rule-based import as far as the table, and `Sample type` through to the JavaScript error.
- **Not seen in the browser:** the sample sheet column, the 500 for single datasets (the parser stops with an `AssertionError`) and the editor's message.

</details>

## Context

The matching came in 25.1 with 🔀 #20288. Related to 🔀 #25257, which is in 26.2: before it, a column that Galaxy ignores shifts the cells of the columns after it. So a fix for 25.1 to 26.1 needs that part too. Otherwise, with `Genotype` to the left of `URI`, the genotype would become the link.

## Proposed Approach

Match whole words, and accept everyday words such as `type`, `name` or `genome` only if they are the whole header, apart from a number or a word such as "forward". In sample sheets, never let an extra column replace the link or the identifier.

<details><summary>Details</summary>

- **Everyday words** (`name`, `type`, `genome`, `build`, `info`, `tag`, `extension`): only as the whole header. Longer names go on the list, such as `File type`, `Data type`, `Genome build`, `Reference genome`, `Group tags` and `General Purpose Tag`, which is Galaxy's own label.
- **Words that only mean one thing** (`uri`, `url`, `md5`, `sha256`, `list identifier`): as whole words at either end, so `forward_url`, `FASTQ URL` and `Checksum (MD5)` still work.
- **Numbers and position words** ("forward", "reverse", "inner", "outer", "optional") are taken out first.
- **Sample sheets:** ignore extra columns that are read as a link or an identifier, because the template has its own. Don't use a name column as the identifier. Whole words alone don't solve this, because `Name` stays a known header.
- **Both copies** follow `rule_target_column_specification.yml`. It has no header that must not match, although both tests support `maps_to: null`. Add `Urine`, `Sample type`, `Genome size` and the like there.

A sketch of this rule keeps all 88 spellings found in Galaxy's templates, help sheet, labels, tests and example sheets. It does change sheets that work today: `Sample name` and `Dataset name` no longer name a dataset, and `Genome assembly` no longer sets the build.

</details>

## Alternative Approaches

Only `uri` and `url` could be made stricter, or Galaxy could keep guessing and say what it guessed. The first leaves `Genotype` and `Genome size`, and the second leaves the work to the user.

<details><summary>Alternatives In Detail</summary>

### Alternative: Only accept a number or the end of the word after `uri` and `url`

<details><summary>Description</summary>

#### Details

A change of a few lines that hardly any working sheet would notice.

#### Why the proposed approach is preferred

`Urine` is the rarer case. `Sample type` and `Genotype` are common in lab sheets and stop the import, and `Patient name` loses samples.

</details>

### Alternative: Match whole words everywhere

<details><summary>Description</summary>

#### Details

One rule for all names, with no list of everyday words. `Genotype` and `Urine` would be ignored.

#### Why the proposed approach is preferred

`Sample type`, `Genome size` and `Patient name` would still be misread.

</details>

### Alternative: Tell the user how each column was read

<details><summary>Description</summary>

#### Details

The server already returns this in `parse_log`, and the client doesn't show it. Ignored columns aren't in the log yet.

#### Why the proposed approach is preferred

It is a good addition, but the sheet would still have to be changed by hand.

</details>

</details>
