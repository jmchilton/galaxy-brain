# Debrief: samples with the same identifier are lost

## Result

The claim is right, and now reproduced with whole imports. Checked on 2027-01-01 on test servers, with `dev` at `f7bed96c7b2` and `release_25.1` at `41ee2dc2dd0`:

| What | How | Result |
| --- | --- | --- |
| Sample sheet of a workflow input, pasted links | [reproduce_browser.py](reproduce_browser.py), in the browser | `dev`: all four cases lose samples. 25.1: three of them do (one timed out at first and passed when run again). The fourth, pairs in two columns, shows an empty sheet there, which #25247 fixed in 26.1 |
| Upload form, files straight into a list | [reproduce_upload.py](reproduce_upload.py), in the browser on `dev` | One file of two |
| Fetch API, each kind of collection | [reproduce_server.py](reproduce_server.py), both versions | Same results on both. Links without a name were only run on `dev` |
| Parser of uploaded sheets | [reproduce_workbook.py](reproduce_workbook.py), both versions | Accepts repeated and empty identifiers |

New compared with the earlier records:

- **Automatic pairs** with the same file names are lost as well, and the pair that remains has the first sample's values with the second's files. That is the worst case, because the sheet looks complete and the result is wrong.
- **The upload form** loses files in the same way, from 26.1 (beta) and 26.2 (the only upload form).
- The files that are left out are in the history, but hidden. The earlier record said they are separate items.

## What the fetch API does with repeated identifiers

| Collection | Stored |
| --- | --- |
| `list`, `paired`, `sample_sheet`, two elements with the same name | The last |
| `list:paired`, `sample_sheet:paired`, two pairs with the same name | One pair with the files of the last. In a sheet, with the values of the first |
| `list:paired`, one name with `forward` in one part and `reverse` in another | Both, merged into one pair. Nothing is lost |
| `list:list`, one name with different members | Both, merged. Nothing is lost |
| `list`, links without a name that end in the same file name | The last. The name is made when the job runs |
| Empty names | Stored as `None`, and two of them count as repeated |

`POST /api/dataset_collections` refuses repeated names with a 400. It accepts one empty name.

## Where the fix belongs

All three places, for different reasons:

1. **The function that makes the names** causes the common case. Fixing it makes the import work instead of stopping it.
2. **The sheet's check before it sends** is needed for uploaded sheets, tabular datasets and, before `dev`, cells that were emptied by hand. Before 26.2 it is also needed for repeated names typed in a cell, because the check in the cell compared the wrong field until #24050.
3. **The server** is the only place that covers API clients. It can't replace the other two. I tried a check of the request on `dev` ([patch](server_check_experiment.patch), an experiment and not a proposal for the code). The sheet then said "Cannot read properties of undefined (reading 'jobs')" and lost the typed values.

With that check, the upload, fetch and landing tests in `test_dataset_collections.py` and `test_landing.py` pass, except `test_upload_sample_sheet_paired`. That test calls both files of its pair `forward` by mistake.

## Duplicates and overlap

Nothing covers it. Searched issues and PRs, open and closed, for sample sheets, duplicate, repeated and unique identifiers, and same names in uploads and collections, and the galaxy-brain records.

- `rule_builder_empty_identifiers_25_1` checks identifiers in the rule builder only. Its issue, [empty_list_identifier_becomes_none](../empty_list_identifier_becomes_none/index.md), also lists refusing empty names on the server as an alternative.
- `fetch_import_failures_26_2` adds `missingLinksMessage` to the sheet, for rows without a link, and changes how the form reports a refused import. A check for identifiers belongs next to it, so the two will conflict in `SampleSheetGrid.vue` and perhaps `SampleSheetWizard.vue`. Neither branch fixes this.
- `collection_bad_checksum_25_1` and `import_checksum_columns_25_1` don't touch identifiers.

## Oldest release

25.1, where sample sheets are new. `withAutoListIdentifiers` is the same there as on `dev` except for a `console.log`. `CollectionBuilder.get_level`, `add_dataset` and `persist_elements_to_hdca` are the same in 25.1 to `dev`. `SampleSheetGrid.vue` was rewritten in 26.2 (#24050), so a check in the sheet won't merge forward without conflicts. The upload form's part starts in 26.1.

## Choices for the implementer

- **Release for the server check.** It refuses requests that are accepted today, though each of them loses data. `dev` is the careful choice. The client parts fit 25.1, and the upload form 26.1.
- **Sub-collections with the same name.** Refuse only when two elements end up in the same place, or any repeated name? The proposal allows merging, because nothing is lost. In sample sheets a repeated name should always be refused, because the second row's values are dropped.
- **Names.** `quant_2` says nothing about the sample. Using the folder (`s1`) would be better for this layout and worse for others. Galaxy uses three styles for repeated names: `_2` in the sheet, `_1` in the upload form and ` (1)` in the list builder.
- **Elements without a name** in an API request are only seen by a check in the job.
- **One empty identifier** in a sheet becomes `None` without a loss. The proposed check in the sheet stops it too. The server check as proposed doesn't.

## Review

A fresh subagent checked the proposal against the code, the cited PRs and the logs of these runs. It found no duplicate and no wrong premise, and agreed on one issue. It corrected what the sheet and the list builder do with repeated names and since when, and which file the upload form keeps. It added the data landing page, which sends repeated names unchecked too (read, not run), and that the client drops the API's error message.

Not run: 26.0 to 26.2, where the code concerned was compared instead, and the two README links in "To reproduce". The runs used generated links with the same file names.
