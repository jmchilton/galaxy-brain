**Recommendation: the scope stays as it is. Add nothing and drop nothing.** Both expansions did what they were for, and what is left either fails visibly, has another branch, or can wait for an issue of its own. I would change the packaging, though: the commits from 26.2 should be a PR of their own, because they are useful now and the rest has to wait for `collection_bad_checksum_25_1`.

Run via opus at high effort.

Third evaluation, at `e74afd2f9d8`, after the [first](earlier_drafts/1/scope_evaluation.md) and the [second](earlier_drafts/2/scope_evaluation.md).

## Questions for John

| Question | Recommendation |
| --- | --- |
| Keep, drop or split off the refusal, `8aa31ac96fb`? | **Keep**, as a commit that can be dropped alone. [Why](#the-refusal-keep) |
| A separate PR for the four picks and the line limit? | **Yes**, and it can go first. [Why](#the-picks-from-262-a-pr-of-their-own) |
| Which goes first, this or `collection_bad_checksum_25_1`? | **That one**, then this one soon after, in the same point release. [Why](#merge-order) |

So the order is: the picks, `collection_bad_checksum_25_1`, the rest of this branch. The first two don't depend on each other.

## Possible Decompositions

The branch adds 156 lines of code and about 410 of tests, in 19 commits. By subject:

| | Piece | Commits | Needs |
| --- | --- | --- | --- |
| 1 | From 26.2: columns at their own positions, delimiter from whole lines, short rows; and the line limit | `0e52ec6a9cc`, `47235871cf5`, `1290029e0cd`, `0a7816e0ca5`, `52ced7f0f97` | – |
| 2 | Rule builder: SHA names, blank cells | `c4bdfd88b11`, `1dadeee84e5`, `3a966e2380d`, `125596ffff8`, `928f34745fe` | – |
| 3 | Sample sheet: second checksum column, all tag columns | `e67079817ad`, `f2995c6fc7d`, `8d7cfe9c09e`, `92f5f154f7d`, `e74afd2f9d8` | 2, for the table of names |
| 4 | Uppercase checksums | `2b07839e845` | – |
| 5 | Refuse one checksum for two files | `a7c5d1787bf`, `8aa31ac96fb` | 1, to read the right cells; 2, so that blank cells are a way out |

`c1b7de83fcb` simplifies tests of 1 and 2.

- **One PR** with everything.
- **Two PRs:** 1, then 2 to 5. This is what I recommend above.
- **Three PRs:** 1, then 2 to 4, then 5.

## As implemented (recommended)

Each checksum is read from its own column, sent under the right name and compared with its own file, in any case. Longer text sheets can be read, and one checksum for two files is refused.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes everything the issue lists, and what would have hidden it</li><li>Three rounds of review; the last found no bug that the branch causes in normal sheets</li><li>Every part can be dropped alone</li></ul> | <ul><li>SHA columns of sample sheets need `collection_bad_checksum_25_1`</li><li>Twelve files conflict when merging into 26.2</li></ul> |

## The refusal: keep

A sheet for rule-based import is refused if a row has two links and a checksum, but not two checksum columns of that kind.

| Pros | Cons |
| --- | --- |
| <ul><li>**Worth more after `collection_bad_checksum_25_1`:** there, such a sheet fails the whole collection, after both files were downloaded</li><li>The message comes before the import and says what to add</li><li>26 lines of code that only add, and it reverts cleanly</li></ul> | <ul><li>Changes behavior on a release branch</li><li>With deferred links, such a sheet imports today, and one file fails later</li><li>Has to be placed by hand in `parse` from 26.2 on</li></ul> |

- **Drop it?** Then the user gets a checksum error about a file that is fine.
- **Split it off?** That PR would need this one and hold 26 lines. Nothing is gained, because a reviewer who objects can ask to drop the commit.

The PR text should name it as the one change of behavior.

## The picks from 26.2: a PR of their own

Take the four picks and the line limit out of this PR, as a backport PR for `release_25.1`.

| Pros | Cons |
| --- | --- |
| <ul><li>**They needn't wait.** The rest has to follow `collection_bad_checksum_25_1`, which waits for a decision</li><li>They help sheets without checksums too</li><li>Quick to review: already in 26.2, three of them by mvdbeek</li><li>They merge into 26.0 and 26.1 without conflicts</li></ul> | <ul><li>One more PR, and the checksum PR should follow it</li><li>Needs two new branches, because the picks are in the middle of the pushed one</li></ul> |

**Keep the line limit with the picks.** 25.1 looks at 1,024 characters. The pick alone raises that to 65,536 for one long line, and guessing takes longer the more text there is.

<details><summary>Details</summary>

**How:** I tried it in a throwaway clone of today's `release_25.1`.

1. A new branch with the five commits of piece 1, in the order above. They apply without conflicts, and the 45 parser and workbook tests pass.
2. A second new branch on top of it, with the other 14 commits in their order. They apply without conflicts too, and the files are the same as on this branch.

The pushed branch stays as it is. Opening the backport PR and keeping this branch doesn't work well: once the PR is merged, this branch conflicts in `fetch/workbooks.py` and `test_workbook_util.py`.

If John prefers one PR, nothing has to change.

**What the picks fix:** the share of text sheets with 20 rows that can't be read, from 150 made-up sheets each, half with commas and half with tabs. With the picks, every number is 0%.

| Sheet | No checksum | MD5 | SHA256 |
| --- | --- | --- | --- |
| One link of random length | 0% | 69% | 65% |
| Two links of random length | 53% | 79% | 95% |
| One ENA link | 0% | 50% | 50% |
| Two ENA links | 0% | 100% | 100% |

**Merging into 26.2:** keep the `_sniff_sample` of 26.2, which also leaves out blank lines, but with the limit of 8,192. The branch with that change for 26.2 can be merged before or after.

</details>

## Merge order

`collection_bad_checksum_25_1` first, this one soon after, both in the same point release.

| Only merged so far | What goes wrong |
| --- | --- |
| This one | A wrong SHA checksum in a collection gives an empty, green dataset. Today SHA1 and SHA256 stop the import, and SHA512 is ignored. SHA columns of sample sheets are still ignored |
| `collection_bad_checksum_25_1` | A blank `MD5` cell, a right checksum in capitals, or one checksum for two files now fails the **whole collection**, and no longer one file |

The first loses data without a message, so it is worse. The second is loud, but it hits sheets that are right. That is why there shouldn't be a release between them.

<details><summary>Details</summary>

**Ran:** the upload job with a list of two files, on `release_25.1`, on each branch, and on both merged. With only `collection_bad_checksum_25_1`, a blank checksum and one in capitals each fail the collection. Merged, capitals pass. Blank cells are left out by the rule builder, so the job doesn't get them.

**The one conflict** is in `data_fetch.py`, and whoever merges second has it. Take that branch's side, and have its `_item_hashes` return the checksums in lowercase. Done that way, 148 tests of the parsers, the upload job and materialization pass. Taking that side alone would drop the lowercase step.

**What that branch waits for:** whether to take out four commits about landing pages. They don't touch the files of this branch, and the conflict is the same with the smaller version. If John decides that a wrong checksum should fail only its file, the order stays the same.

**After both:** import a sample sheet with a wrong `SHA256` once. It should fail.

</details>

## Expand: blank lines in text sample sheets (follow-up)

A text sample sheet with a blank line, even at the end, can't be read: `IndexError`. The picks fixed the same error for rule-based import.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>One condition, in a function that the branch changes</li><li>An empty last line is easy to make</li></ul> | <ul><li>Not about checksums, and the branch doesn't change it</li><li>Fixed in 26.2 in another way, which reads on after the blank line</li></ul> |

It is the best of the candidates, but an issue serves it as well. The same line is in 26.0 and 26.1. If the picks become their own PR, it would fit there.

## Expand: other problems of import sheets (leave out)

The reviews found these again. Nothing new speaks for adding them here.

| Problem | Why not here |
| --- | --- |
| Instructions of a generated workbook are sent as the checksum of a blank cell | About 50 lines here, a few on 26.2. Worth an issue there. The file fails, and the message shows the text |
| An empty Excel heading hides the columns after it | The same in every release, and the user sees that the column is missing |
| An empty optional second link becomes a file | `rule_builder_empty_identifiers_25_1` is about empty links |
| `Group Tag` and `Name Tag` are ignored in sample sheets | A missing feature in every release |
| A second `Genome`, `Type`, `Name` or `Info` column is ignored | A file has only one of each |
| A CSV with a header and one short row isn't read | The same on 25.1. The fix in 26.2 also stops accepting other delimiters |
| A cell over 8,192 characters can break the delimiter | On 25.1 that starts at about 1,000 |

## Contract: only the prepared issue

Leave out the tag columns and uppercase checksums as well as the picks.

| Pros | Cons |
| --- | --- |
| <ul><li>Smaller, and only what the issue says</li></ul> | <ul><li>**Tags:** the branch makes the second column show its own cells, so editing it would do nothing</li><li>**Uppercase:** after `collection_bad_checksum_25_1`, a right checksum in capitals would fail the whole collection</li></ul> |

## The base: check before opening

The index calls 25.1 the oldest supported release. 25.1.0 came out on 2025-12-12, and `SECURITY.md` gives releases 12 months of security support, which ended three weeks ago. PRs are still being merged into `release_25.1`, the last one today. If it closes, 26.0 is the next base: the picks apply there without conflicts, and the whole branch conflicts only in `RuleCollectionBuilder.vue`.

## What was checked

- **Ran**, in a throwaway clone: the two new branches, the parser on made-up sheets, the upload job on both branches and merged, the revert of the refusal, and trial merges into 26.0 to `dev` and the sibling branches.
- **Only read:** the client code and the debriefs. No client test, server or browser was run, and nothing on the branch was changed.
