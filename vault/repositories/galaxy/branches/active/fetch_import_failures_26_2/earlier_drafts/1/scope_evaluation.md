Run via Opus 5.6 at inherited effort.

# Scope evaluation

**Recommendation: expand, by exactly one thing. Make the link columns of the sample sheet editable, with their tests, and keep everything else as it is.** A broken link is the likeliest reason for a failed import. The form now names it and keeps what was typed into the sheet, but the link itself can't be corrected there. Going back a step to correct it discards the sheet. The data landing page already lets people edit links.

**The size:** about 20 lines in `SampleSheetGrid.vue`, two or three unit tests, one more step in the existing browser test, and changed keystrokes in one ChIP-seq browser test.

**Outside this branch, but it should reach 26.2 too:** [#25489](https://github.com/galaxyproject/galaxy/pull/25489) fixed edited collections on the data landing page, on `dev` only. On 26.2, a collection whose link is corrected on that page is refused. See [below](#expand-edited-collections-on-the-data-landing-page).

Reviewed at `907881ed793`.

## Possible Decompositions

Without the generated `schema.ts`, the branch adds 1,298 lines and removes 287. Of the added lines, 545 are code and 753 are tests. In landing order, as the commits are now (their lines add up to slightly more, as later commits change earlier ones):

| | Piece | Commits | Lines (+/-) | Needs |
| --- | --- | --- | --- | --- |
| 1 | Tests that pass before the fix, and tidier browser tests | `4c6d3bc58b7`, `e05f0758293` | 400 / 67 | – |
| 2 | Follow an import as one state | `3f1f8cf1a88` | 112 / 123 | 1 |
| 3 | A required input stays empty after its import failed | `ae929e2529f` | 21 / 4 | – |
| 4 | The sample sheet form survives a failed history refresh | `50b21228d46` | 48 / 1 | – |
| 5 | Document what an `ok` fetch job means | `a38e842ab7c` | 22 / 1 | – |
| 6 | Report failures on the landing page and in the sample sheet form | `d4860590553` | 613 / 67 | 2, and 3 for its browser test |
| 7 | The same in the rule builder | `907881ed793` | 117 / 59 | 6 |
| 8 | Editable links in the sample sheet (recommended here) | – | small | 6, for its browser test |

Ways to group them:

- **Two PRs:** 3 and 4 as follow-ups to #25258, then the rest. 3 and 4 fix things that already go wrong when the job itself fails.
- **Three PRs:** 3 and 4; then 1, 2, 5, 6 and 8; then 7. The rule builder is a file of 2,130 lines with its own reviewers, and its part stands alone once 6 is in.
- **Documentation first:** 5 alone, with the API test from 1. It tells API clients what to check and has no client code. Then the forms.
- **By form:** 6 can be split into the shared code with the landing page, and then the sample sheet with 3, 4 and 8. It's one commit now, so this takes work.

## As implemented

The sample sheet form, the rule builder and the landing page name each item that failed and why. They tell a partial failure from a complete one, keep what was typed, and say when the import can't be checked. The API description says what to check after an `ok` job.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers every form in the issue, through one shared composable</li><li>No other client code makes the same mistake ([below](#expand-other-code-that-starts-a-fetch-job))</li><li>Reviewed and tested as it is</li></ul> | <ul><li>The sample sheet form names a broken link that can't be corrected there</li><li>Failures in folders and archives are partly guessed</li><li>Merging forward to `dev` conflicts in 8 of its files</li></ul> |

<details><summary>Conflicts with dev, from a trial merge</summary>

`CollectionCreatorIndex.test.ts` (both sides add it), `SampleSheetWizard.vue`, `FormData.vue`, `FormData.test.ts`, `RuleCollectionBuilder.vue`, `navigation.yml`, `test_data_landing.py` and `test_uploads.py`. `dev` has replaced Bootstrap components there, moved `FormData` to `modelValue`, and removed Handsontable from the rule builder. The branch `collection_bad_checksum_25_1` doesn't conflict with any file of this one.

</details>

## Expand: make the sample sheet's links editable (recommended)

Let people edit the link columns of a sheet made from links, as they already can edit the element identifier.

| Pros | Cons |
| --- | --- |
| <ul><li>Finishes what the branch started: see the reason, correct the link, import again</li><li>Small, and the request is already built from the edited rows</li><li>The same as on the landing page</li><li>`dev` still has the same read-only columns, so nothing is done twice</li></ul> | <ul><li>Two more cells to tab through in each row of a paired sheet, one in a simple one</li><li>`test_collection_input_sample_sheet_chipseq_example_from_uris` types with Tab and has to change</li></ul> |

<details><summary>Details</summary>

**Why they are read-only:** no reason is recorded. `editable: false` came with the first version (`d26605517e0`), whose message doesn't mention it, and `42b01a09c98` kept it. The code doesn't need it: `fetchElementForRow` reads `url` and `url_1` from the row, and nothing else is derived from them after the sheet is filled. The identifier is a column of its own.

**What to build,** in `leadingColumns()`:

- `editable: true` for the link columns. Sheets made from an existing collection have no link column and stay as they are.
- A setter that trims the value and refuses an empty one, with a message like the other columns have. Only the second link of `sample_sheet:paired_or_unpaired` may be empty. Without this, an empty second link in a paired sheet throws an error that isn't shown.
- No other check of the link. The pattern for text columns would refuse every URL, and Galaxy already gives its reason when it refuses one.

**Tests:** the setter and the resulting request in `SampleSheetGrid.test.ts`. In `test_collection_input_sample_sheet_dropped_when_download_fails`, correct the link, import again, and check that the sheet is selected with its typed value. In `_chipseq_data_entry`, a row of links needs three tabs where it now has one.

**Don't use `suppressNavigable`** to save the tabs: the cells could then not be reached with Tab at all.

</details>

## Expand: carry typed values over when the source changes

Keep the columns people filled in when they go back and paste other links.

| Pros | Cons |
| --- | --- |
| <ul><li>Also helps people who go back for another reason</li></ul> | <ul><li>No safe way to match old and new rows: the link is what changed, and the identifier is made from it</li><li>A wrong match puts a sample's values on another sample, without a message</li></ul> |

Not recommended. Editing the link in place makes it mostly unnecessary.

## Expand: edited collections on the data landing page

On 26.2, editing any cell of a collection breaks its import. Dropping the collection's name is real, but it's the smallest part.

| Pros | Cons |
| --- | --- |
| <ul><li>Without it, correcting a link after a failed import works for separate datasets but not for collections</li></ul> | <ul><li>Already fixed on `dev` by #25489</li><li>A partial fix makes it worse: once such requests are accepted, files that the table can't show are lost without a message</li><li>The full fix is 23 commits and about 900 lines with tests, including sample sheet landings</li><li>`collection_bad_checksum_25_1` has some of the same commits, waiting for John</li></ul> |

**Not in this branch.** Backport the landing part of #25489 on its own, as the [checksum branch's evaluation](../collection_bad_checksum_25_1/scope_evaluation.md) also suggests. Fixing only the name here would change nothing for users, as the request is refused anyway.

<details><summary>What happens on 26.2</summary>

- **Collections:** `nestedItemWithIdentifier` creates elements with only a name, and nothing adds `src`. The request model accepts an element only with `src` or with nested `elements`, so Galaxy refuses the request. `tableToRequest` also leaves out the name.
- **`list:paired` and `list:paired_or_unpaired`:** the identifier is looked up under the wrong key, which throws an error before anything is sent. The **Import** button then seems to do nothing.
- **Separate datasets:** these import after an edit, but `deferred`, `info` and checksums given as a `hashes` list are dropped.
- **Unedited collections** aren't affected. They are sent as they came.

The file is the same in 25.1, where the checksum branch's evaluation ran it against the request model and got the same results.

Of the `dev` commits, the ones that make edited collections work apply cleanly to this base (`060605b11b0`, `8ea18650cb5`, `d8da748b4d1`, `6e4f178ee6d`, and the read-only identifiers in `48c267975e9`). Three that prevent lost files conflict (`aa68c98fce6`, `5db0c7fd8e2`, `5b59fcebf4e`), as `dev` has the sample sheet code around them.

</details>

## Expand: import the rest after a partial failure on the landing page

Offer the failed items again, or let people remove rows, when some of the data arrived.

| Pros | Cons |
| --- | --- |
| <ul><li>The page is a dead end now: the good data is there, and the failed links can only be imported somewhere else</li></ul> | <ul><li>Not caused by the branch: the page already ended after any `ok` job</li><li>A new feature with its own questions: remove rows, or only offer what failed?</li><li>Folders and archives can't be matched to their failed files</li><li>For collections it needs the fix from #25489 first</li></ul> |

Not recommended here, but the best next step after the backport. Reloading doesn't help much: a private landing can only be claimed once, and a public one shows all its rows again, so the good data would be imported twice. The message does contain the failed link, so it can be pasted into the upload form.

<details><summary>How it could work</summary>

Show the page again with a request that contains only what failed. Listed datasets come back in `outputs` in the order of the request, which `fetchImports.ts` already relies on, and named collections are linked to the job. Folders and archives would have to be left out, with a note. This is simpler than removing rows and can't import the good data twice.

</details>

## Expand: link what the job creates to the job, on the server

Record the nested datasets, the contents of archives and unnamed collections as outputs of the job.

| Pros | Cons |
| --- | --- |
| <ul><li>The client would no longer guess, and about 50 lines of `fetchImports.ts` could go</li><li>Two imports at the same time couldn't show each other's failures</li></ul> | <ul><li>`creating_job` is used in many places: rerun, error reports, provenance, workflow extraction, cancelling a job, and the sanitizing of displayed output</li><li>Changes what is recorded for good imports too</li><li>A comment in the code says that the simple version breaks unit tests</li></ul> |

Not recommended on a release branch. It's worth its own issue for `dev`, together with the archive that fails without leaving anything.

## Expand: other code that starts a fetch job

**No other caller reports a failed download as a success after looking only at the job.** All of them were read:

| Caller | What it says | Verdict |
| --- | --- | --- |
| Upload activity and upload dialog, all methods including remote files, links and collections (`useUploadSubmission`, `useUploadBatchOperations`) | Follows the datasets and collections themselves (`uploadDatasetMonitorStore`) and marks a failed one as an error | Right, but it gives no reason, only "An error occurred with this dataset." |
| Rule builder in the collection dialogs | Uses the code fixed here | Fixed |
| Import from a ZIP archive (`zipExplorer.ts`) | Opens a page that says the files "will be available", before the request is even accepted | Doesn't look at the job or anything else |
| Example data of a visualization (`VisualizationExamples.vue`) | "is being uploaded", once the request is accepted | True when it's shown |
| `UploadQueue` (`upload-queue.js`) | – | Nothing uses it but its test |
| `create` in `utils/data.js` | Passes the response on | Nothing in the client calls it; outside plugins might |
| Galaxy's tool test client (`interactor.py`) | – | Handled by #23636 |

Three related weaknesses, none of them a false success and none for this branch:

- **The upload activity doesn't give the reason.** For a collection it's one line, as the history already has `populated_state_message`. For a dataset it takes another request. A good small issue of its own, and the closest relative of this one.
- **The ZIP page** can't show an error at all: the wizard that would show it has already been left.
- **An uploaded file that fails stays selected in a workflow form.** Only the sample sheet form reports a failed item to the input (`failed-data`). Read, not tried.

## Contract: only check what the response names

Leave out folders, archives and unnamed collections, which Galaxy doesn't link to the job.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the guess and about 50 lines</li></ul> | <ul><li>The landing page would show "Data imported successfully." again for those</li></ul> |

Not recommended. That is the bug this branch fixes.

## Contract: leave out the two older commits

Take out `ae929e2529f` and `50b21228d46`, which come from a review of #25258.

| Pros | Cons |
| --- | --- |
| <ul><li>Less to review in `FormData.vue`</li></ul> | <ul><li>A failed sheet would be replaced by another collection in a required input</li><li>A failed history refresh would remove the form while it waits</li><li>Failures are reported more often now, so both would show more often</li></ul> |

Not recommended.

## Contract: leave out the rule builder

| Pros | Cons |
| --- | --- |
| <ul><li>Leaves out the largest file</li></ul> | <ul><li>The issue names it, and it would report success after failed downloads again</li><li>It would keep its own polling</li></ul> |

Not recommended. If the PR feels too large, split it as above.

## Smaller items from the reviews

None should be added.

| Item | Why not |
| --- | --- |
| A light request for the job's state (performance) | Helps large imports, but it's a change to the API for every client |
| Faster `creating_job` and collection queries (performance) | On the server, and only slow if thousands of files in an archive fail |
| The extra empty dataset of a folder | How the server imports folders, also when they succeed |
| A model for the response of the fetch API (thermo-nuclear) | Useful, but a change to the API's types for every client, so for `dev` |
| Splitting `RuleCollectionBuilder.vue` and `FormData.vue` | Not on a release branch |

## What was checked

- **Read:** the whole diff, the code of every caller above, and the request model. On `dev`, `fetchModels.ts` and the description of #25489.
- **Ran:** only Git, for trial merges with `dev`, with the checksum branch and of single `dev` commits. Nothing was merged or changed.
- **Not run:** any test, type check, server or browser. That a corrected collection is refused on 26.2 is read here; the run was the checksum branch's, on the same file.
- **Assumed:** that an edited link reaches the request like the other columns do, and that the tab order is the only thing in the browser tests that changes.
- **Couldn't check:** how often landings contain collections, and whether the backport of #25489 is already planned.
