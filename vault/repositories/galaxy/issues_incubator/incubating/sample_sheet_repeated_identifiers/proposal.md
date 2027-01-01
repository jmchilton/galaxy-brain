# Importing samples with the same identifier keeps only one of them, and Galaxy says it worked

When two rows of a sample sheet, or two files uploaded into a list, have the same identifier, Galaxy stores only one of them and gives no message.

A sample sheet is a collection with a table. Each row has the links to one sample's files, its identifier (its name in the collection) and values such as its condition.

Nobody has to type the same name twice. Many tools give their results the same file name for every sample, and Galaxy makes the identifiers from the file names:

| Pasted into a sample sheet | Condition typed for it | Identifier from Galaxy | Stored |
| --- | --- | --- | --- |
| `https://example.org/s1/quant.sf` | control | `quant` | ❌ |
| `https://example.org/s2/quant.sf` | treated | `quant` | `quant`, treated |

The form then says "Sample sheet collection successfully created!", and the collection is green. The file of `s1` is imported too, but as a hidden dataset in no collection.

**With pairs, the values of one sample end up with the files of another.** Galaxy pairs these four links by itself:

| Forward and reverse | Condition typed for it | Identifier from Galaxy |
| --- | --- | --- |
| `s1/reads_1.fq`, `s1/reads_2.fq` | control | `reads` |
| `s2/reads_1.fq`, `s2/reads_2.fq` | treated | `reads` |

One pair is stored: `reads`, ❌ **control, with the files of `s2`**.

The same happens in other places:

| What | What is stored |
| --- | --- |
| Three links that end in `reads.fq.gz`, in a sample sheet | ❌ Two samples of three, `reads` and `reads.fq` |
| Three pairs pasted in two columns, in a sample sheet. Galaxy leaves the identifiers empty | ❌ One pair called `None`, with the values of the first pair and the files of the last |
| **Upload** with "Create a collection from these files", two files called `quant.sf` | ❌ A list with one file |
| `POST /api/tools/fetch`, the request behind all of these, with two files of the same name in one list, pair or sample sheet | ❌ The last file only |

**To reproduce,** open **Upload** > **Paste Links/URLs** on 26.2 and add these links. Check "Create a collection from these files", type a name and click **Start**. The list has one item.

```
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/README.rst
https://raw.githubusercontent.com/galaxyproject/planemo/master/README.rst
```

The same links do it in the sample sheet of a workflow with a sample sheet input, through **Pasted Table**.

Galaxy doesn't allow repeated identifiers elsewhere:

- The form that builds a list from datasets in the history numbers repeated names, and refuses one that is typed: "Collections cannot have duplicated names".
- The rule builder stops with "Duplicate identifiers detected, collection identifiers must be unique."
- `POST /api/dataset_collections` answers 400, "Found duplicated element identifier name".
- Since 26.2 the sample sheet itself refuses a repeated name that is typed in a cell. It doesn't check the names it starts with.

<details><summary>Why it happens</summary>

1. **The names.** `withAutoListIdentifiers` in `client/src/components/Collections/sheet/workbooks.ts` makes names unique and strips the extension afterwards, which takes the number along: the second `quant.sf` becomes `quant.sf_2`, then `quant`. Names of automatic pairs, and of files left unpaired beside them, aren't made unique at all. Rows pasted in two columns get no name.
2. **The sheet.** `enforceColumnUniqueness` runs only when a cell is edited. Before 26.2 the check in the cell looked at the wrong field, so it never found a repeated name. Nothing checks the rows when **Import** is clicked. An uploaded sheet, or a pasted table or tabular dataset with a column of names, can have repeated or empty identifiers as well.
3. **The upload form.** `buildCollectionUploadPayload` in `client/src/utils/upload.ts` makes the names of pairs unique, but not those of a flat list.
4. **The server.** `POST /api/tools/fetch` accepts such a request. When the job's files are stored, `CollectionBuilder.add_dataset` puts each one in a dictionary by its identifier, so the last one wins. (Since 26.2 the upload form sends a list in reverse order, so there it is the first file that is kept.) `get_level` gives two sub-collections with the same name the same builder and keeps the sheet's values of the first. An empty identifier is stored as `None`.

The page for data landings, where another site hands Galaxy a list of files to import, sends the request on as it came. It checks only names that are edited there.

</details>

<details><summary>What was checked, and on which version</summary>

Real imports on a test server, with small generated links that end in the file names above, on `dev` (`f7bed96c7b2`) and `release_25.1` (`41ee2dc2dd0`):

| Case | `dev` | `release_25.1` |
| --- | --- | --- |
| Sample sheet in the browser: same file names, and automatic pairs with the same file names | One of two samples stored | The same |
| Three `reads.fq.gz` in the browser | Two of three stored | The same |
| Pairs pasted in two columns in the browser | One pair called `None` of three | The sheet stays empty, which #25247 fixed in 26.1 |
| Upload form, two local files or two links with the same name, into a list | One file in the list | This form isn't in 25.1 |
| `POST /api/tools/fetch` with repeated names, for sample sheets, `list`, `paired` and `list:paired`, and with empty names, for sample sheets and `list` | One stored, job and collection `ok` | The same |

The parser of uploaded sheets accepts repeated and empty identifiers on both. 26.0 to 26.2 weren't run. There, the code that makes the names and the code that stores the elements is the same as on `dev`, and so is the upload form's `buildCollectionUploadPayload` in 26.1 and 26.2. The data landing page was only read.

</details>

## Context

- The sample sheet is from 🔀 #19305 (25.1). 🔀 #21855 added uploading straight into a collection, to the beta upload form of 26.1, which 🔀 #22787 made the default in 26.2. What the fetch API does is older.
- Related to 🔀 #25247, which made pairs pasted in two columns reach the sheet in 26.1. Its [review](https://github.com/galaxyproject/galaxy/pull/25247) already suggested filling in their names.
- Related to 🔀 #24050, which made the sheet refuse a repeated name that is typed, in 26.2.
- Related to 🔀 #25538, which stopped sheets from losing the rows below a blank row.

## Proposed Approach

Make the names unique where Galaxy makes them, check the sheet before it is sent, and refuse repeated identifiers in the fetch API as `POST /api/dataset_collections` does. The first two fix the forms. The third protects every other client, and can be a separate PR, because it refuses requests that are accepted today.

<details><summary>Details</summary>

- **Names in the sheet:** strip the extension first, then number the names that are taken, for single files, automatic pairs and unpaired files alike. Skip a name that is already taken, for example by a file that really is called `quant_2.sf`. The result of the first example is `quant` and `quant_2`, which can be edited in the sheet. Name pairs pasted in two columns from their two file names, with `guessNameForPair`, and make those unique too.
- **Check in the sheet:** when **Import** is clicked, stop if an identifier is missing or repeated, and name the rows by their links. This covers uploaded sheets and tabular datasets too. A sheet with a single empty identifier, which is imported as `None` today, would also stop.
- **Upload into a list:** number repeated names, as the same form does for pairs.
- **Fetch API:** answer 400 if two elements of a collection would end up in the same place, or if two samples of a sheet have the same identifier. Two parts of a nested list with the same name but different members lose nothing today, so they can stay allowed. `test_upload_sample_sheet_paired` has to change with it: it calls both files of its pair `forward` by mistake, and passes with half a pair. Data landings go through the same validation when they are created, so the site that makes one gets the error, not the person who opens it.
- **Message of the API:** `fetchDatasetsToResponse` in `client/src/api/tools.ts` drops the error of a refused request. The sample sheet, the rule builder and the data landing page all use it, and should show the API's message before the API refuses more.
- **Elements without a name** get theirs from the link when the job runs, so a check of the request doesn't see them. The job could check again before it returns its files.

</details>

## Alternative Approaches

Checking only on the server would stop the loss everywhere, but the sheet needs its own check first. Making repeated names unique on the server would hide a mistake in a hand-made sheet.

<details><summary>Alternatives In Detail</summary>

### Alternative: Only refuse on the server

<details><summary>Description</summary>

#### Details

A check of about 25 lines covers the sheet, the upload form, landing requests and API clients.

#### Why the proposed approach is preferred

The sheet would stop with a useless message and lose what was typed. With such a check added on `dev`, the import of two `quant.sf` ended in "Error importing data: Cannot read properties of undefined (reading 'jobs')", and the sheet came back without the typed values. The names that Galaxy makes would also still be wrong, so the import would be refused for something the user didn't do.

</details>

### Alternative: Make repeated names unique on the server

<details><summary>Description</summary>

#### Details

The fetch job could number repeated names, so that nothing is refused.

#### Why the proposed approach is preferred

If someone's sheet has `s1` twice, one of them is probably a mistake, and `s1_2` hides it. Columns of a sheet can also point to another sample by its identifier, such as its control, and that would become ambiguous. `POST /api/dataset_collections` refuses too.

</details>

### Alternative: Use the folder in the name

<details><summary>Description</summary>

#### Details

For `s1/quant.sf`, the folder is the sample's name, so `s1` would be a better identifier than `quant`.

#### Why the proposed approach is preferred

It depends on how the files are laid out, and other links have folders that mean nothing. It could be added later. The names must be unique either way.

</details>

</details>
