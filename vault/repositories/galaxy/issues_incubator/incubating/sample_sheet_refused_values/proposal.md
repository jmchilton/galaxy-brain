# If a workflow doesn't accept a value in a sample sheet, Galaxy only notices after the downloads and doesn't say which value is wrong

One wrong value in a sample sheet makes the whole import fail after the downloads, with an error that names neither the value nor the reason, and everything typed into the sheet is gone.

A sample sheet is a collection with a table. Each row has the link to one sample's file, its identifier, and values such as its batch. A workflow can say which values a column accepts. This one wants batches written as `batch_1`, and a dose from 1 to 10:

| Element identifier | Batch | Dose |
| --- | --- | --- |
| s1 | batch_1 | 1 |
| s2 | ❌ monday | ❌ 50 |

| When | What Galaxy does today |
| --- | --- |
| The values are typed | Takes them, without a mark or a message |
| **Import** is clicked | Starts the job and downloads all files |
| The job has ended | "Unknown error encountered while running your data import job, this could be a server issue or a problem with the upload definition.." |
| The sheet after that | Starts over. All values have to be typed once more |
| The history | Keeps a sample sheet with "0 datasets" and a clock, as if it were still being made |

The reason is known. The workflow's author even wrote it: "Write the batch as batch_1." But it is only in the details of the job.

**So a check makes a workflow harder to use, not easier.** A tutorial's workflow had one for empty conditions. It was taken out again because of this error.

**It isn't only about validators.** The sheet doesn't check what comes from a table, or cells that nobody touched:

| Value | In the sheet | After **Import** |
| --- | --- | --- |
| Typed, refused by a validator | Looks fine | ❌ Unknown error |
| From a pasted table, refused by a validator | Looks fine | ❌ Unknown error |
| From a pasted table, `control` where only `wt` and `mut` are allowed | Looks fine | ❌ Unknown error |
| From a pasted table, `two` for a whole number | "Invalid Number", but **Import** works | ❌ Unknown error |
| Required, with a list of allowed values, nothing chosen | Empty | ❌ Unknown error |
| Required, identifier of another sample, nothing chosen | Empty | ❌ Unknown error |
| Required number of a workflow made in the editor, nothing typed | Empty | ❌ Unknown error |
| A sheet for datasets that are already in Galaxy, refused by a validator | Looks fine | ⚠️ Fails at once with the reason, but not which sample or column. The typed values are gone |

If one of a hundred rows is wrong, nothing says which.

**To reproduce,** import this workflow and run it. Click **Create**, choose **Pasted Table** and click **Next**. Paste the two links and click **Next**. Type `monday` into one cell of Batch, and click **Import**. The other cell stays empty, which the validator refuses too.

```yaml
class: GalaxyWorkflow
inputs:
  samples:
    type: collection
    collection_type: sample_sheet
    column_definitions:
    - name: Batch
      type: string
      optional: false
      validators:
      - type: regex
        expression: ^batch_[0-9]+$
        message: Write the batch as batch_1.
steps: {}
```

```
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/1.bed
https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data/2.bed
```

<details><summary>Why it happens</summary>

- **The check is at the end.** `validate_row` in `lib/galaxy/model/dataset_collections/types/sample_sheet_util.py` knows all rules of a column. For a fetch request it runs when the job's results are collected. `POST /api/tools/fetch` creates the collection and the job without it.
- **The sheet knows fewer rules.** `parseSampleSheetValue` in `useSampleSheetGrid.ts` checks the type, the allowed values and the characters. It doesn't read `validators`, and it only runs for cells that are edited, not for rows from a table or for cells left alone.
- **The reason is dropped.** The job ends with the message "Failed to collect job outputs: Write the batch as batch_1." `fetchJobErrorMessage` in `client/src/api/tools.ts` only reads the job's `stderr`, which is empty.
- **The sheet starts over.** `SampleSheetWizard.vue` removes the sheet while it waits for the import, and makes a new one from the links afterwards.
- **The collection stays `new`.** Nothing marks it as failed if its rows are refused.

</details>

<details><summary>What was checked, and on which version</summary>

Each row of the two tables was done in a browser on `release_26.2` (`11dcd0b704f`) together with 🌿[sample_sheet_empty_optional_cells_26_2](https://github.com/jmchilton/galaxy/tree/sample_sheet_empty_optional_cells_26_2), which only changes empty cells of optional columns. The links were those of small files. There is one exception: for the number of a workflow made in the editor, the browser showed the empty cell, and the result is from the API.

`POST /api/tools/fetch` with a refused value answers 200. The job then fails, and the collection stays `new`. The steps to reproduce were done with 🌿[fetch_import_failures_26_2](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2) merged as well. They gave the same error, but that branch keeps the typed values.

From the code, 25.1, 26.0, 26.1 and `dev` (`a6a05e651e6`) do the same: the sheet doesn't read validators, the request isn't checked, and the same message is shown. Before 26.2, the values of a pasted table weren't read, so there this is about typed values and uploaded files.

</details>

## Context

- Sample sheets and their validators are from 🔀 #19305 (25.1). Validators can be set in a workflow file, not yet in the workflow editor.
- 🔀 #24050 (26.2) made the sheet show a message when it refuses a typed value of the wrong type.
- 🌿[fetch_import_failures_26_2](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2) keeps the typed values after a failed import and shows why a request was refused. It is about failed downloads, and still shows "Unknown error" here.

## Proposed Approach

Check the rows when the request arrives, before anything is created or downloaded, and name every cell that is refused:

> Batch of s2: Write the batch as batch_1.
> Dose of s2: Value ('50') must fulfill (1 <= value <= 10)

The form then shows this above the sheet, which keeps its values.

<details><summary>Details</summary>

- **Server:** `POST /api/tools/fetch` runs the same check that runs at the end of the job today. The check at the end stays.
- **No import that works today may be refused.** So the early check has to leave some requests to the job:
  - Collections of another type, such as `list`. They can have `column_definitions` too, but their rows are never checked.
  - Elements without a name, or made from an archive or a folder. Only the job knows all identifiers then.
  - Repeated identifiers. Galaxy keeps the values of the first pair with a name, but of the last single file, and never checks the others.
- **Which values:** if a sample has values in the `rows` of the target and in its own `row`, those in `rows` count, as in the job.
- **Only for imports:** the check belongs to the import request itself, not in `validate_and_normalize_targets`, which other requests use too.
- **Message:** each refused value with its column and sample. `POST /api/dataset_collections`, which the form uses for existing datasets, should say the same.
- **One message has a gap:** for a number out of range it says "Value ('%s') must fulfill…", as `InRangeParameterValidatorModel` doesn't pass the value on.
- **Form:** show the error of the request, and keep the sheet while importing. Both are in `fetch_import_failures_26_2`.
- **Collections that stay `new`:** the form no longer makes them. Other clients still can, for example with an archive. Marking such a collection as failed, with the reason, would be a separate small change where the job's results are collected (`output_collect.py`).
- **Later:** the sheet could mark the refused cells, if the error also lists them as data.

In a trial of the server's part, on top of `fetch_import_failures_26_2`, the form named the refused cells at once and kept the typed values. Nothing was added to the history.

</details>

## Alternative Approaches

The sheet could check the validators itself, or the form could show the reason from the job. We prefer one check on the server, because it knows all rules, covers every way to fill a sheet, and also helps clients of the API.

<details><summary>Alternatives In Detail</summary>

### Alternative: Check validators in the sheet

<details><summary>Description</summary>

#### Details

`parseSampleSheetValue` could read the three kinds of validators: regular expression, length and range. A wrong value would be refused while typing, as a wrong type is now.

#### Why the proposed approach is preferred

Regular expressions are for Python, and JavaScript reads some of them differently or not at all. The sheet could then refuse a value that is right. It would also need the check for rows from a table and for cells left alone. It is a good addition for length and range, where the answer is certain, but it can't replace the check on the server.

</details>

### Alternative: Show the reason from the job

<details><summary>Description</summary>

#### Details

`fetchJobErrorMessage` could show the job's messages when `stderr` is empty. That is a small change, and would help for other import jobs that fail this way.

#### Why the proposed approach is preferred

The files would still be downloaded first, only the first wrong value would be reported, and a broken collection would stay in the history. It is useful as well, for what only the job can check.

</details>

### Alternative: Ask the server while typing

<details><summary>Description</summary>

#### Details

A new endpoint could check a sheet without importing it, and the sheet could mark each cell.

#### Why the proposed approach is preferred

It needs a new API and more requests. The proposed check is needed anyway for other clients, and its error can carry the same information.

</details>

</details>
