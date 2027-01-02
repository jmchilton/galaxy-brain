**Recommendation: one small expansion. Show the name of each pair in the pairing preview, as the form now shows the new names in a list.**

Run via Opus 5.6 at medium effort.

It takes about ten lines in `CollectionCreationConfig.vue` and a changed test. Nothing should come out. Read at `3d7acdc57e8`; nothing was run.

| Scope | Answer |
| --- | --- |
| Show the names of pairs before the upload | **Add** |
| As implemented | Complete for the reported bug |
| Better names for pairs that share only an extension | Separate issue, already prepared |
| Let the user edit the names of pairs | Leave out |
| Clean up the names of pairs and library datasets | Leave out |
| Show the new name in the table row | Leave out |
| Smaller: only number the names in a list | No |
| Refuse repeated names in `POST /api/tools/fetch`; share the numbering with the sample sheet | Already decided: not here |

## Possible Decompositions

The branch adds 450 lines, 253 of them in tests, and removes 144. It could be split like this, in order:

| PR | Contains | Depends on |
| --- | --- | --- |
| 1. Pasted texts without content | Build the items once, leave empty texts out, and their tests | Nothing |
| 2. Names of pairs | One function that names pairs, keep names that come up once, and their tests | Nothing |
| 3. Repeated names in a list | Numbering, the preview and the browser test | 1 and 2 |

The expansion needs only 2, but fits best in 3, beside the other preview.

## Recommended: show the names of pairs before the upload

Add the name that each pair will get to its row in the pairing preview, numbered or not.

| Pros | Cons |
| --- | --- |
| <ul><li>Two pairs called `reads` become `reads` and `reads_1`, and today the form doesn't say so. The branch fixes the same silence for lists</li><li>The branch changes which pair gets which number, so reviewers will look at these names</li><li>A bad name can be seen, and avoided by renaming the files</li><li>`getPairNames` already gives the names, and the preview already gets the uploaded items</li></ul> | <ul><li>Longer rows in the preview</li><li>Makes existing bad names visible, such as `.fastq`</li></ul> |

<details><summary>Details</summary>

- **`CollectionCreationConfig.vue`:** call `getPairNames` in `filePairs`, and show the name in each row, for example `Forward reads_1.fq + Reverse reads_2.fq → reads`.
- **Odd number of files:** `getPairNames` logs a warning about the last file. Pass it only the files that have a partner, or the warning appears on every edit.
- **Test:** extend "shows which files become a pair" in `CollectionCreationConfig.test.ts` with two pairs of the same name. A browser test isn't needed.
- **The shown names are the sent names.** Both come from the same function, with the same items in the same order. 26.2 reverses only lists, not lists of pairs.

</details>

## As implemented

All files of a list are kept, with numbers for repeated names and a preview of them. Pairs are named in one place, and empty pasted texts no longer count as files.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the upload form's part of the issue for all five ways to add files</li><li>Includes a related bug, where an empty text hid that a file would be dropped</li></ul> | <ul><li>Numbers are announced for lists, but not for pairs</li></ul> |

## Better names for pairs that share only an extension

`treated.fastq` and `control.fastq` become a pair called `.fastq`. Use `treated_and_control`.

| Pros | Cons |
| --- | --- |
| <ul><li>A poor name in the same form, easier to notice with the expansion</li></ul> | <ul><li>The cause is in `pairing.ts`, which this branch doesn't touch. The fix also changes the list builders in the history</li><li>No file is lost</li><li>It has its own [prepared issue](../../../../../issues_incubator/incubating/paired_list_identifier_only_extension/index.md), and the bug is older than this form</li></ul> |

## Let the user edit the names of pairs

Add a text field for the name of each pair.

| Pros | Cons |
| --- | --- |
| <ul><li>The list builder in the history allows it</li></ul> | <ul><li>A new feature, with its own checks for empty and repeated names</li><li>Renaming the files in the form already changes the name</li></ul> |

## Clean up the names of pairs and library datasets

Names in a list lose folders, `%20` and `Galaxy5-[…]` before they are sent. Do the same for library datasets, and before naming pairs.

| Pros | Cons |
| --- | --- |
| <ul><li>One rule for all names, and a simpler `getListNames`</li></ul> | <ul><li>Changes names in collections that work today</li><li>No file is lost without it</li></ul> |

## Show the new name in the table row

Mark the row of a numbered file in the table. The implementation review suggested saying which row is meant.

| Pros | Cons |
| --- | --- |
| <ul><li>Clearer when many files have the same name</li></ul> | <ul><li>Changes the tables of all five ways to add files</li><li>The preview lists the files in the order of the table</li></ul> |

## Smaller: only number the names in a list

Leave out the shared naming of pairs, the change to their numbers, and the fix for empty texts.

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer files to review</li><li>The numbers of pairs stay as they are</li></ul> | <ul><li>Brings back two copies of the code that names pairs, and a second rule for numbers</li><li>The preview could again announce a number that isn't used</li></ul> |

## Other points from the reviews

- **`processDirectBatch`** doesn't number names, but nothing calls it outside its tests. Removing it is a separate cleanup.
- **Names near 255 characters** can become too long with a number. The import then fails with an error, and no file is lost silently. Too rare to add code for.
- **Splitting `upload.ts`** would make merging to 26.2 harder.

## Already decided

- **Refusing repeated names in `POST /api/tools/fetch`** stays out. It is a separate question for John, probably for `dev`.
- **Sharing the numbering with the sample sheet** comes after that branch is merged forward from 25.1.
- **Base and extent:** `release_26.1`, client only.
