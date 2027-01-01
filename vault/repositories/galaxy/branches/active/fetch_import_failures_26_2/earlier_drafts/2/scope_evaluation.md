Run via Opus 5.6 at inherited effort.

# Scope evaluation, second round

**Recommendation: expand, by exactly one thing. When a row of a paired sample sheet has no second link, clicking Import should say so and name the row.** Today nothing happens and no message appears. This is about 10 lines in `SampleSheetGrid.vue` and one unit test, in a commit of its own. Everything else stays as implemented, and nothing should be added after this.

**It belongs here** because it's the one case left in these three forms where an import the user started fails without a word, apart from the landing page problem that #25489 fixes. The remedy is also new in this branch: since the last expansion, the missing link can be typed into the sheet.

**It's a close call.** The gap is older than the branch and has nothing to do with downloads. Keeping the branch as it is would be fine too, if another round costs more than the message is worth.

**One other bug needs its own fix, on 25.1:** the reverse file of a paired sheet gets the checksum of the forward file. See [below](#expand-the-checksum-of-the-reverse-file).

Reviewed at `04e7d2f5a41`. The [first evaluation](../1/scope_evaluation.md) recommended editable links, which are in.

## Possible Decompositions

Without the generated `schema.ts`, the branch adds 1,492 lines and removes 322. Of the added lines, 607 are code and 885 are tests. In landing order, as the commits are now:

| | Piece | Commits | Lines (+/-) | Needs |
| --- | --- | --- | --- | --- |
| 1 | Tests that pass before the fix, and tidier browser tests | `38d4b7f0f43`, `4d7eb18db74` | 409 / 67 | – |
| 2 | Refactoring: an import is followed as one state | `615c5885f7d` | 112 / 123 | 1 |
| 3 | Refactoring: the first columns of a sample sheet in one list | `044e9ed8a4f` | 30 / 26 | – |
| 4 | Retry after timeouts and a proxy's own errors | `bf8f5788ff6` | 17 / 2 | – |
| 5 | Import takes values whose cell is still open | `ac050d60614` | 2 / 0 | – |
| 6 | Two fixes from the older review: a required input stays empty, and the wizard survives a failed history refresh | `fa803d5eaf9`, `0025962b970` | 69 / 5 | – |
| 7 | Document what an `ok` fetch job means | `a9a4be19510` | 38 / 2, 16 generated | – |
| 8 | Report failures on the landing page and in the sample sheet form | `9fea88f7a08` | 611 / 78 | 1, 2, 4, 5, and 6 for its browser test |
| 9 | The same in the rule builder | `28cf005ac75` | 156 / 59 | 8 |
| 10 | Editable links in the sample sheet | `04e7d2f5a41` | 114 / 11 | 3, and 8 for its browser test |
| 11 | Name the row without a second link (recommended here) | – | about 35 | 3, and useful only with 10 |

Ways to group them:

- **Two PRs, small fixes first:** 4, 5 and 6, then the rest. The first is under 100 lines, and each part fixes something that goes wrong without the reports too.
- **Three PRs by subject:** 4, 5 and 6; then 1, 2, 7, 8 and 9 (the issue); then 3, 10 and 11 (correcting the sheet). This keeps the two expansions apart from the issue. It's the cleanest cut, as 3, 10 and 11 touch mainly the two grids.
- **Four PRs:** as above, with 9 on its own. `RuleCollectionBuilder.vue` is a large file with its own reviewers.
- **Documentation first:** 7 alone, with the API test from 1. It has no client code.
- **Only the retries apart:** 4 alone, as it's the only commit whose effect reaches beyond the import forms.

## As implemented

The three forms name each item that failed and why, tell a partial failure from a complete one, and keep what was typed. A broken link can be corrected in the sheet and imported again. The API description says what to check after an `ok` job.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers every form in the issue, through one composable</li><li>See the reason, correct the link, import again: works in the sample sheet and for separate datasets on the landing page</li><li>Hardened twice</li></ul> | <ul><li>A paired sheet with a missing second link still does nothing on Import</li><li>Failures in folders and archives are partly guessed</li><li>Merging forward to `dev` conflicts in 9 files (trial merge)</li></ul> |

## Expand: say which row has no second link (recommended)

Before sending a sheet, check that every required link is there. If one is missing, show a message with the column and the row, and send nothing.

| Pros | Cons |
| --- | --- |
| <ul><li>The user learns why nothing is imported, and can fix it in the sheet</li><li>Replaces a `throw` whose comment asks for something better</li><li>Uses what the branch already has: `uriColumns` says which link is optional</li><li>`dev` has the same `throw`, so nothing is done twice</li></ul> | <ul><li>Older than the branch, and not a failed download</li><li>Another commit to review after two rounds</li></ul> |

<details><summary>What to build</summary>

**In `SampleSheetGrid.vue`:**

- In `attemptCreateViaFetch`, look for rows where a column of `uriColumns` that isn't `optional` is empty. If there are any, call `Toast.error` and return without emitting `on-fetch-target`.
- Name the column's title and the first row's identifier, and say how many more there are: `"URI 2 (Reverse)" is missing for "sample 1" and 2 more rows.` If the identifier is empty, give the row's number.
- Remove the `throw` in `fetchElementForRow`. A missing second link there then always means an unpaired file.

A toast is how this sheet refuses other values. The red alert above it is for an import that was sent.

**One test** in `SampleSheetGrid.test.ts`: a `sample_sheet:paired` sheet with a missing second link sends nothing and names the row. After the cell is filled, the import is sent. The existing test that a `paired_or_unpaired` sheet sends such a row as `unpaired` stays. No browser test.

**Not part of it:**

- A check in the server's parser. Pasted links without a header don't pass through it, and the sheet is a better place to fix the gap.
- A general handler for errors in `attemptCreate` of `useCollectionCreator.ts`. It's shared by all collection builders.
- Other checks of a row, such as an empty identifier.

**How rows get there:** the parser was run with a pasted sheet with a header. It refuses a missing first link with a good message, but returns a missing second one as `url_1: ""`. Two pasted columns with an empty second cell lead to the same row (read).

</details>

## Expand: the checksum of the reverse file

For a workbook with two checksum columns, use the second one for the reverse file.

| Pros | Cons |
| --- | --- |
| <ul><li>About 5 lines in a file this branch changes, and a corrected test</li><li>A correct workbook is imported wrongly today</li></ul> | <ul><li>About which data is sent, not about what people are told</li><li>25.1, 26.0 and 26.1 have the same lines, so a fix here leaves them out</li><li>A reviewer would have to find it in 1,500 lines about something else</li></ul> |

**Not in this branch, but it shouldn't wait.** It needs its own issue and a small branch from `release_25.1`. It should land before or with `collection_bad_checksum_25_1`. After that branch, a correct workbook of this kind would probably fail with a wrong checksum, and the sheet couldn't be corrected, as both columns show the same value.

<details><summary>Details</summary>

- **Confirmed:** the parser returns `hash_md5` and `hash_md5_1` (run on this branch). The grid reads only `hash_md5` for both columns (read, here, on `dev`, and on 25.1 to 26.1).
- **Fix:** one function for the field of an extra column, `type` or `type_type_index`, used in `extraColumn` and in `attachExtraMetadata`.
- **The test** "applies workbook metadata to the forward or reverse URL its column names" passes only because its row has a key that the parser doesn't return. It has to change.
- **Not run:** what becomes of the reverse file, now or with the checksum branch.

</details>

## Expand: connect `isBusy` in the rule import wizard

Disable the buttons of `BuildFileSetWizard.vue` while a folder is being listed, as the sample sheet wizard does.

| Pros | Cons |
| --- | --- |
| <ul><li>Two lines, and two more to reset it after an error</li></ul> | <ul><li>About choosing files, before any import</li><li>Connecting it alone would lock the wizard after a folder can't be listed</li></ul> |

Not recommended. The more useful part is the missing reset: `setRemoteFilesFolder` leaves the flag set after an error, so the sample sheet wizard stays locked today (read, not tried). Both belong in one small PR of their own.

## Contract: keep the new retries out of the stores

Undo `bf8f5788ff6`, or give the import forms their own list of errors.

| Pros | Cons |
| --- | --- |
| <ul><li>The branch would change nothing outside the import forms</li></ul> | <ul><li>A timeout while checking would count as a failed import again, which was a real finding</li><li>Or the same question would have two answers in the code, which the last review removed</li></ul> |

Not recommended. The effect is wider than the debriefs say, but small.

<details><summary>What it reaches</summary>

- **Where:** the history and job stores, and every store that uses `useKeyedCache`: datasets, collections, invocations, job parameters and others, 11 in all.
- **What changes:** after a 408 or an unusual 5xx code, they ask up to three more times, with growing pauses. An error that stays is shown some seconds later.
- **Only reading:** these stores retry requests that load something, so nothing is done twice.
- **501 is now retried too,** although asking again can't help there. No request of these stores was found that Galaxy answers with 501, so it isn't worth an exception.

The PR text should mention it. If a reviewer objects, the commit can be split off, but then it has to land first.

</details>

## Contract: leave out the editable links

Drop the last commit.

| Pros | Cons |
| --- | --- |
| <ul><li>114 lines less, and nothing else depends on it</li></ul> | <ul><li>The form would name a broken link that can't be corrected there</li></ul> |

Not recommended. It can still be split off, as shown above.

## Expand: weaknesses of other callers

These were judged again, and the answer is the same: none reports a false success, and none belongs here.

| What | Size | Why not here |
| --- | --- | --- |
| **The upload activity doesn't give the reason,** only "An error occurred with this dataset." | One line for collections, which already have `populated_state_message`. For datasets, `misc_info` takes another request, so about 20 lines and tests | The closest relative, and the best next step. But it's another component with its own monitor, and doing only collections would be odd. It deserves its own small issue |
| **The ZIP import** opens a page saying the files "will be available", before the request is accepted | A new way to show errors on that page | Needs a design of its own |
| **A failed upload stays selected in a workflow form.** Only the sample sheet reports a failed item to the input | The upload panel would have to tell the form when a dataset fails later | Connects two parts that don't know each other yet |

## Considered before, unchanged

The reasons in the [first evaluation](../1/scope_evaluation.md) still hold for these:

- Carry typed values over when the source changes: no safe way to match the rows.
- Import the rest after a partial failure on the landing page: a feature with its own questions.
- Link everything a job creates to the job, on the server: worth an issue for `dev`.
- Leave out folders and archives, the two older fixes, or the rule builder: each would bring back a wrong message.

**Tracked elsewhere:** archives that can't be downloaded, wrong checksums in collections, column validators and empty number cells of sample sheets, and edited collections on the landing page (#25489).

## What was checked

- **Read:** the changes to the client code outside the tests, the debriefs of both rounds, and the code around each candidate, also on `dev` and 25.1 to 26.1 for the two sample sheet bugs.
- **Ran:** a script with the sample sheet parser for missing links and two checksum columns, and trial merges. The branch merges with today's `release_26.2` without conflicts.
- **Not run:** tests, type checks, a server or a browser. That Import shows nothing when a second link is missing is read, here and in the [review](../../subagents/normal_review_rescope.md).
