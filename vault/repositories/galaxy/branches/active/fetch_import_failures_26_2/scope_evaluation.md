Run via Opus 5.6 at inherited effort.

# Scope evaluation, third round

**Recommendation: keep the branch as implemented.** It covers every form in the issue, and a broken or missing link can now be corrected where it's reported. What is left is either small or doesn't belong to this issue.

**One bug found here should get its own issue and branch soon: the sample sheet loses samples when rows have the same identifier or none, and the form still says "successfully created!"** Galaxy's own automatic names cause this for links that end in the same file name, such as `s1/quant.sf` and `s2/quant.sf`. It was known in part, but thought to end in an error. I'd fix it apart from this branch because 25.1 has it too and it has nothing to do with failed imports. Adding it here is the one expansion with a good case, so it's the [question for John](#expand-refuse-rows-with-a-missing-or-repeated-identifier).

Reviewed at `f2f65373963`. The evaluations before this are in [round 1](earlier_drafts/1/scope_evaluation.md) and [round 2](earlier_drafts/2/scope_evaluation.md). Both of their expansions are in.

## Possible Decompositions

Without the generated `schema.ts`, the branch adds 1,603 lines and removes 328. Of the added lines, 642 are code and 961 are tests. The pieces in landing order, with approximate sizes, as later corrections are counted with the piece they belong to:

| | Piece | Lines (+/-) | Needs |
| --- | --- | --- | --- |
| 1 | Tests that pass before the fix, and tidier browser tests | 410 / 70 | – |
| 2 | Refactoring: an import is followed as one state | 110 / 125 | 1 |
| 3 | Refactoring: the first columns of a sample sheet in one list | 30 / 25 | – |
| 4 | Retry after timeouts and a proxy's own errors | 17 / 2 | – |
| 5 | Import takes values whose cell is still open | 2 / 0 | – |
| 6 | Two fixes from the older review: a required input stays empty, and the wizard survives a failed history refresh | 70 / 5 | – |
| 7 | Document what an `ok` fetch job means | 22 / 1 | – |
| 8 | Report failures on the landing page and in the sample sheet form | 670 / 110 | 1, 2, 4, 5, and 6 for its browser test |
| 9 | The same in the rule builder | 170 / 65 | 8 |
| 10 | Editable links in the sample sheet | 115 / 10 | 3, and 8 for its browser test |
| 11 | Name the rows that lack a link | 80 / 10 | 3, and useful only with 10 |

Ways to group them:

- **One PR,** reviewed by commit. Each piece is its own commit or a few.
- **Two PRs, small fixes first:** 4, 5 and 6, then the rest. The first is under 100 lines, and each part fixes something that goes wrong without the reports too.
- **Two PRs, issue and sheet:** 1, 2 and 4 to 9, then 3, 10 and 11. The second is about 225 lines, nearly all in the two grids. The [first expansion](alts/expansion_1.md) and the [original scope](alts/original_scope.md) also exist as branches, without the corrections made since.
- **Three PRs by subject:** 4, 5 and 6; then 1, 2, 7, 8 and 9; then 3, 10 and 11. This is the cleanest cut.
- **Four PRs:** as above, with 9 on its own. `RuleCollectionBuilder.vue` is a large file with its own reviewers.
- **Documentation first:** 7 with the API test from 1. It has no client code.

## As implemented (recommended)

The three forms name each item that failed and why, tell a partial failure from a complete one, and keep what was typed. Broken and missing links can be corrected in the sheet. The API description says what to check after an `ok` job.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers every form in the issue through one composable</li><li>See the reason, correct the link, import again: works in the sheet, and for separate datasets on the landing page</li><li>Hardened three times, and the third round found only small things</li><li>Merges with today's `release_26.2` without conflicts</li></ul> | <ul><li>"Successfully created!" can still be wrong, for the identifiers above</li><li>Failures in folders and archives are partly guessed</li><li>Merging forward to `dev` conflicts in 9 files (trial merge)</li><li>Large for a release branch, though 60% is tests</li></ul> |

The PR text should mention that the retries also reach the stores for histories, jobs, datasets and collections.

## Expand: refuse rows with a missing or repeated identifier

Before sending a sheet, check that each row has an identifier of its own, as the branch already checks the links. Also make the automatic names unique.

| Pros | Cons |
| --- | --- |
| <ul><li>Worse than a failed download: samples are missing from the sheet and nothing says so</li><li>The form is one of the three that this branch makes honest</li><li>About 15 lines, next to the new check for links, which already looks at every row</li></ul> | <ul><li>All downloads work, so it isn't this issue</li><li>25.1 has the same problem with repeated names, and a fix here leaves it out</li><li>Part of the fix is how names are made, a new subject for reviewers of 1,600 lines</li><li>`rule_builder_empty_identifiers_25_1` is already at work on empty identifiers in the rule builder, from 25.1</li></ul> |

**Not in this branch, but it shouldn't wait.** The best place is a small branch from `release_25.1`, next to or together with the one for the rule builder. Nothing tracks it for the sample sheet yet. If John would rather have it here, it fits: the check would extend `missingLinksMessage`.

<details><summary>What happens, and how it was checked</summary>

| Rows | Identifiers sent | What Galaxy stores |
| --- | --- | --- |
| Pasted, one link per line: `s1/quant.sf`, `s2/quant.sf` | `quant`, `quant` | One sample, the last |
| The same with three `reads.fq.gz` | `reads`, `reads.fq`, `reads.fq` | Two of three samples |
| Three pairs pasted in two columns without a header | none | One pair called `None`, with **the values typed for the first pair and the files of the last** |

In each case the collection is `ok`. In a flat sheet, the datasets that were left out are still in the history as separate items.

**Ran,** on the code of this branch: the function that makes the names, the request model (accepts empty names), the workbook parser (accepts empty and repeated ones), and the code that stores a fetch job's results.

**Read:** that the sheet doesn't check its first rows, only edits. That `fetchImports.ts` finds nothing wrong, as no item has failed. That the function that makes the names and the server code that loses the rows are the same in 25.1 and on `dev`.

**Not run:** a whole import on a server or in a browser.

**Known before:** the [review of #25247](../../../reviews/archived/25247/initial_review.md) found the empty names after a two-column paste, which that PR made reachable in 26.1, but expected the import to fail with an error. It doesn't. The repeated names for a sheet were not recorded anywhere I found.

**Cause of the repeated names:** `withAutoListIdentifiers` adds `_2` to the whole file name and then strips the extension, which takes the `_2` along.

**What to build:**

- Strip the extension first, then make the names unique.
- Name the rows of a two-column paste with `guessNameForPair`, as davelopez suggested in #25247.
- Refuse the import if an identifier is missing or repeated, and name the row by its link.

</details>

## Expand: the small leftovers of the third round

| Item | Why not |
| --- | --- |
| The alert of an earlier failed import stays when another workbook is dropped onto the sheet | One line, but rare. The next import clears it |
| Only the landing page stops a second import if the first can't be checked | The sheet and the rules would be locked with what was typed into them. Both forms say to look in the history |
| A browser test for the message about missing links | Nothing in it needs a browser |

| Pros | Cons |
| --- | --- |
| <ul><li>Small</li></ul> | <ul><li>None changes what users are told in a common case</li><li>Each would restart the checks of a finished branch</li></ul> |

Not recommended.

## Contract: leave out the corrections in the sheet

Drop the editable links and the message for rows that lack one, or only the message.

| Pros | Cons |
| --- | --- |
| <ul><li>About 195 lines less, and the branch is only about the issue</li><li>Nothing else depends on them</li></ul> | <ul><li>The form would name a broken link that can't be corrected there</li><li>Without the message, **Import** does nothing for a pair that lacks a link</li></ul> |

Not recommended. If the PR feels too large, split it as above instead.

## Contract: keep the new retries out of the stores

| Pros | Cons |
| --- | --- |
| <ul><li>The branch would change nothing outside the import forms</li></ul> | <ul><li>A timeout while checking would count as a failed import again, or the same question would have two answers in the code</li></ul> |

Not recommended. This round's [measurements](performance_challenges_debrief.md) found at most three more requests per item, as after a 503 before.

## Considered before, unchanged

The reasons in the earlier evaluations still hold for these:

- Carry typed values over when the source changes: no safe way to match the rows.
- Leave out folders and archives, the two older fixes, or the rule builder: each would bring back a wrong message.
- Disable the rule import wizard while a folder is being listed: about choosing files, before any import.

## Follow-ups

In the order I'd do them. None needs this branch first.

1. **Missing and repeated identifiers in sample sheets,** from 25.1, see above.
2. **The reverse file's checksum in paired sheets,** from 25.1, before or with `collection_bad_checksum_25_1`. See [round 2](earlier_drafts/2/scope_evaluation.md#expand-the-checksum-of-the-reverse-file).
3. **The upload activity doesn't say why an import failed,** only "An error occurred with this dataset."
4. **Import the rest after a partial failure on the landing page,** once edited collections work there.
5. **The ZIP import** says the files "will be available" before its request is accepted.
6. **Link everything that a fetch job creates to the job,** on `dev`. The forms would no longer have to guess.
7. **A wizard that stays locked after a folder can't be listed** (read, not tried).

**Tracked elsewhere:** archives that can't be downloaded, wrong checksums in collections, column validators and empty number cells of sample sheets, and edited collections on the landing page (#25489).

## What was checked

- **Read:** the whole diff apart from some tests, the debriefs of all three rounds and the issue.
- **Ran:** the scripts for identifiers described above, on an exported copy that has been deleted, and trial merges with today's `release_26.2` and `dev`. The conflicts of `collection_bad_checksum_25_1` with this branch are the ones it already has with the base.
- **Not run:** tests, type checks, a server or a browser.
- **Not seen:** the final commit series, as it was being rearranged meanwhile.
