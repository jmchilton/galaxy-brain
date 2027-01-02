Run via Claude Opus 5.6 at medium effort.

- [x] What does the user see when it fails? A red message with the reason if the sheet can't be read, and a list of the ignored columns if it can. Repeated columns and a few older cases give no message or an unclear one.

  <details>

  Read from the code, and the parsers were run on small sheets. The forms were not run for this.

  **Reading the sheet, both forms.** The message starts with "There was an error processing the file." and the last sheet that was read stays.

  - **Not a readable Excel or text file:** Galaxy says so and adds the underlying error.
  - **A row without a link:** "Row 2 has values but nothing in the "URI" column. Fill in that column or clear the other cells."
  - **The file is over 10 MB:** "File size exceeds 10MB limit."
  - **The connection drops:** no message if the file was chosen with the file browser. Older than this branch.
  - **A file that isn't `.xlsx` is dropped:** "Please drop a valid XLSX file." If it is dropped on the table of a sample sheet, there is no message. Older than this branch.

  **Reading the sheet, rule-based import.**

  - **No link column:** "Failed to find any URI or URL like column in the supplied workbook. Call the column with the links "URI" or "URL"." It then lists the columns that Galaxy doesn't use, such as `downloadurl`.
  - **More than two link columns:** the message lists them.
  - **Pairs without a list identifier:** new message that names the columns and says what to add or remove. Before, it was "An internal server error occurred".
  - **Three list identifiers, or two with an optional pair:** new message with the collection type that can't be imported. Before, it was the same internal error.

  **Reading the sheet, sample sheet.**

  - **Galaxy reads the link, the identifier and the workflow's columns by their position,** and doesn't check their headers in an uploaded file. If they are in another order, the table shows the values in the wrong columns. A pasted table gets a message if the workflow's columns are in the wrong order.
  - **A sheet for an existing collection with an unknown or repeated identifier:** a short pop-up names the identifier.

  **Columns that Galaxy doesn't use.**

  - **Ignored:** both forms show "Galaxy doesn't use these columns of the workbook: ..." in a blue box that can be closed. The import can go on.
  - **Right of an empty header in an Excel file:** not read and not named.
  - **Repeated, rule-based import:** with `Genome` and `Build`, the first one counts, and no message says so. Several tag columns are all used.
  - **Repeated, sample sheet:** with two `Tag` columns, or `Genome` and `Build`, the first one counts, and no message says so. The table shows the second column with the values of the first. In a sheet of pairs, a second checksum column is used for the second file.
  - **A name column in a sample sheet:** it replaces the samples' identifiers without a message. This is older, but the branch adds `Sample names` and `Dataset names` to the headers that do it.

  **Importing.**

  - **Something is missing in the rule builder:** **Import** is disabled, and the form says what to do, such as "Name the collection."
  - **Repeated identifiers, rule-based import:** "Duplicate identifiers detected, collection identifiers must be unique."
  - **Galaxy refuses the import,** for example for an unknown file type: both forms show "Cannot read properties of undefined (reading 'jobs')" in place of Galaxy's reason. Older than this branch, which makes it rarer, because `Genotype` and `Sample type` no longer set the file type.
  - **The import job fails:** both forms show the error of the job.
  - **A file can't be downloaded:** the form still reports success. The dataset or the whole collection is marked as failed in the history, with the reason.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check how headers are read, the parsed rows, the messages, and what the form sends.

  <details>

  One list of 107 headers tests both the Python and the TypeScript copy of the rule. It has headers that must be read and headers that must be ignored.

  The fix for a second sheet is only tested in the browser, in `test_second_workbook_replaces_mapping_of_first`.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `3e411ded34b` has only tests and comes first.

  <details>

  It adds headers that must still be read. All 79 cases in the list at that commit give the expected result with the old code.

  The other fixes have their tests in the same commit.

  </details>
- [x] Are the comments free of excess archeology? Yes, they describe the code as it is now.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? No saved workflow changes, but the same sheet can give another result when a workflow is run with a sample sheet.

  <details>

  - **Extra columns that are now ignored:** links, identifiers, and headers such as `Genotype` or `Genome size`.
  - **Headers that were read and are now ignored:** for example `File name`, `Genome (hg38)` and `Tags (comma separated)`. The form names them.
  - **Headers that are newly read:** for example `Sample names` and `Dataset names`, which replace the samples' identifiers.
  - **Group and name tags** of the sheet now arrive on the datasets. Later steps that select by group tag can see them.
  - **A workflow column called `dbkey`** keeps its value if the sheet also has a `Genome` column.
  - **Sheets for an existing collection:** extra columns are no longer shown. They had no effect before.

  In the workflow editor, only the warning about column names changes, and only while a name is being edited. `Genotype`, `Cell type` and `Patient name` no longer give it. Some others, such as `Sample names`, now do. The name is kept in both cases.

  </details>
- [x] Who hits this in practice and what is the evidence? People who add columns of their own to an import sheet; it was found while writing guides, and there is no report from a user.

  <details>

  - **Found** in test runs for a guide about importing with a sheet, on 26.2.rc1. `Urine` made pairs, and `Sample type` stopped the import.
  - **Reproduced** with both parsers on 25.1, 26.2 and `dev`. In the browser, an extra `Download URL` in a sample sheet imported the wrong file, and the collection was reported as created.
  - **Likely, but not measured:** Galaxy's templates invite users to add columns. How often sheets have such headers isn't known.
  - **No matching issue or pull request** was found in Galaxy's repository.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, four simpler ones; each leaves wrong imports or silent losses.

  <details>

  - **Only make `uri` and `url` stricter:** a few lines, but `Sample type` would still stop the import and `Genome size` would still set the genome.
  - **Whole words for all names, without a list of everyday words:** `Sample type`, `Genome size` and `Patient name` would still be misread.
  - **Only tell users how each column was read:** they would still have to change the sheet by hand. The message about ignored columns is part of this branch.
  - **Only the new rule, without the message:** no change of the API. But headers that were read until now would be ignored without a word. This version is kept as a branch.

  Leaving out the fixes for tags and for a second sheet was considered too. It saves about 20 lines, but the new message would then mislead: a group tag would be lost without being named, and a corrected sheet could be read with the old columns.

  </details>
