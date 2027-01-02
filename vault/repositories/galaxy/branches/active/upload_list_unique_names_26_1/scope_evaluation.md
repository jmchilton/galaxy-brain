**Recommendation: keep the branch as it is. It fixes the upload form's part of the issue, and nothing should be added or taken out.**

Run via Opus 5.6 at medium effort.

Second evaluation, read at `b46cc07505f`; nothing was run. The [first one](earlier_drafts/1/scope_evaluation.md) asked to show the names of pairs before the upload, and that is done.

| Scope | Answer |
| --- | --- |
| As implemented | **Keep** |
| Also show names that are only cleaned up | Leave out. The closest call |
| Remove `processDirectBatch` | Separate cleanup |
| Better names for pairs that share only an extension | Separate issue, already prepared |
| Smaller: move the file input reset to its own PR | No |
| Smaller: only number the names in a list | No |

## Possible Decompositions

The branch adds 471 lines, more than half of them in tests, and removes 157. It could be split like this, in order:

| PR | Contains | Depends on |
| --- | --- | --- |
| 1. Choose the same file again | The reset of the file input | Nothing |
| 2. Pasted texts without content | Build the items once, leave empty texts out, and their tests | Nothing |
| 3. Names of pairs | One function that names pairs, keep names that come up once, show the names in the form, and their tests | 2, for the names in the form |
| 4. Repeated names in a list | Numbering, the preview and the browser test | 1, 2 and 3 |

## As implemented

All files of a list are kept, with numbers for repeated names. The form shows these numbers, and the names of all pairs, before the upload starts. Empty pasted texts no longer count as files, and the same local file can be chosen again.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers all five ways to add files, for lists and lists of pairs</li><li>The form and the upload use the same items and the same functions, so they can't show different numbers</li><li>Related bugs in the same code are fixed, each in its own commit</li></ul> | <ul><li>Merging to `dev` has conflicts</li><li>The file input reset has no test of its own</li></ul> |

## Also show names that are only cleaned up

A single `s1/quant.sf` is stored as `quant.sf`, and `Galaxy5-[x].bed` as `x`. The form doesn't say so. The preview could list every name that changes, not only the numbered ones.

| Pros | Cons |
| --- | --- |
| <ul><li>Small: another filter, another text and a test</li><li>The list preview would show every change of a name</li></ul> | <ul><li>The cleanup also happens without a collection, so a preview in the collection settings covers only half of it</li><li>A long list of harmless changes could hide the numbered names</li><li>No file is lost, and it was like this before</li></ul> |

<details><summary>Details</summary>

If this is wanted, the better fix is to show the cleaned name in the table when a file is added. That is for all uploads, and another PR.

</details>

## Remove `processDirectBatch`

It doesn't number names, but only its own test calls it.

| Pros | Cons |
| --- | --- |
| <ul><li>Nobody can use it later and lose files</li></ul> | <ul><li>Changes nothing for users</li><li>It is on `dev` too, which is the better place to remove it</li></ul> |

## Better names for pairs that share only an extension

`treated.fastq` and `control.fastq` become a pair called `.fastq`. The form now shows this name before the upload.

| Pros | Cons |
| --- | --- |
| <ul><li>Easier to notice now</li></ul> | <ul><li>The cause is in `pairing.ts`, which the list builders in the history use too</li><li>It has its own [prepared issue](../../../issues_incubator/incubating/paired_list_identifier_only_extension/index.md)</li></ul> |

## Smaller: move the file input reset to its own PR

| Pros | Cons |
| --- | --- |
| <ul><li>It isn't about names</li></ul> | <ul><li>The browser test needs it under Selenium</li><li>Six lines, the same as in 26.2, so they won't conflict there</li></ul> |

## Smaller: only number the names in a list

Leave out the shared naming of pairs, their preview and the fix for empty texts.

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer files to review</li><li>The numbers of pairs stay as they are</li></ul> | <ul><li>Brings back two copies of the code that names pairs, and a second rule for numbers</li><li>An empty text could again hide that a file is dropped</li></ul> |

## Considered before, still left out

- **Editing the names of pairs:** a new feature. Renaming the files already changes the name.
- **Cleaning up the names of pairs and library datasets:** changes names in collections that work today.
- **Marking the numbered row in the table:** changes the tables of all five ways to add files. The preview has the same order.
- **Names near 255 characters, and extensions such as `.source.py`:** too rare to add code for. No file is lost silently.

## Questions for John

Already decided for this branch, and not recommended here:

- **Refusing repeated names in `POST /api/tools/fetch`** stays out.
- **Sharing code with `sample_sheet_unique_identifiers_25_1`** has to wait until that branch is merged.
- **Base and extent:** `release_26.1`, client only.
