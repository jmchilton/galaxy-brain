# Implementation debrief

**STATUS: READY, but its PR has to wait** until [`upload_list_unique_names_26_1`](../upload_list_unique_names_26_1/index.md) is merged and merged forward. The second scope evaluation keeps the scope, and no review left anything that blocks the branch.

Base `release_26.2` (`6452a70cad8`), head `fcfffcbef88`, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/upload_pairs_by_order/index.md) isn't filed. Client only, plus tests.

## What it does

The upload form pairs files by their order in the table. It didn't say anything when the names showed that samples were mixed up or that forward and reverse were swapped.

- **Doubtful pairs are marked in the preview,** with "Forward and reverse may be swapped." or "These files may not belong together." Above the list, the form says how many there are and suggests sorting by **Name** or looking for a missing file.
- **Nothing is blocked,** and no file changes its place.
- **File names are kept.** The datasets are still called `forward` and `reverse`, and their details show the file they came from.
- **Pairs get clean names.** Two files downloaded from Galaxy, such as `Galaxy5-[S1_R1.fastq].fastqsanger`, now give `S1` instead of `Galaxy-[S1.fastq]`.
- **The table of files stays in sight.** In a low window, the settings for a list of pairs could leave it no room, and then nobody could sort it. Now the whole list scrolls, and a new row for pasted text is scrolled into view.
- **The builder for a single pair shows the same warning.** It also pairs by order, and called swapped files "ready to be created".

## Questions for John

The first six are decisions of the coordinator that you can still change.

| Question | My recommendation |
| --- | --- |
| Is a warning enough, or should the upload be blocked? | **A warning.** The names can be misleading, and then people must be able to go on |
| Should there be a "Pair by name" button, or sorting by itself? | **No.** Sorting by **Name** already fixes most cases. The list builder pairs by name |
| Keep the file names with `created_from_basename`? | **Yes.** The server accepts it already. Tools described in YAML or CWL then see the file name instead of `forward` |
| Base `release_26.2`, on top of `upload_list_unique_names_26_1`? | **Yes.** From 26.2 on this is the only upload form, and the other branch already changes the same preview |
| Leave `_fwd` and `_rev` out of `COMMON_FILTERS`? | **Yes.** The server uses these rules too. Such pairs get no warning and no false alarm |
| Is the remaining false alarm for `treated_1` with `control_1` fine? | **Yes.** The names look just like two forward files |
| Pairs of files downloaded from Galaxy get another name than before. Is that fine? | **Yes.** The parent branch left these names alone on purpose, but `Galaxy-[S1.fastq]` helps nobody |
| Should the table sort by the clean names? Files downloaded from Galaxy are now sorted by their number in the history, so sorting can leave them mixed up | **Yes, as a follow-up.** The warning stays until the pairs fit |

## What the check misses

- **No warning:** `S1.R1` with `S2.R1`, files with different endings (`S1_R1.fastq.gz` with `S2_R2.fastq`), and `wt_R1_1` with `wt_R2_1`.
- **False alarm:** `treated_1` with `control_1`, `sample_R1` with `sample_2`, `S1_R1_1` with `S1_R2_2`, `left_1` with `right_1`. Also `Galaxy5-[S1_R1.fq].fq` with `Galaxy6-[S1_R2.fq].fq`, from a data library or in the builder for a single pair, because only uploads clean up these names.

Sorting by **Name** doesn't help with files downloaded from Galaxy if their numbers put the samples in the wrong order. The warning stays.

## Side effects

- Files that Galaxy only downloads when needed, and that come with a checksum, may be downloaded once more, because Galaxy compares the kept file name too.
- Pasted text keeps "Pasted Dataset 1" as its file name.
- The kept name is the one in the table, which users can edit.

## Scope

One of two allowed expansions was used.

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [clean pair names, and the warning in the builder for a single pair](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](scope_evaluation.md) | As implemented | – |

The commit that keeps the table in sight (`52b756fb74f`, seven changed lines of styles) came after this evaluation and after the reviews. The Selenium run showed that it was needed. It was [reviewed](subagents/styles_review.md) and measured in a browser while polishing, which led to `fcfffcbef88`.

## The parent branch, and merging

The branch starts with the merge commit `f17a45612f0`, which brings in `upload_list_unique_names_26_1` at `8daf3d6e5ae` and adapts its tests to 26.2. The seven commits after it are this branch's own work. The parent branch itself wasn't changed.

**Once the parent is merged into 26.1 and merged forward to 26.2,** drop the merge commit, then open the PR:

```
git rebase --onto upstream/release_26.2 f17a45612f0 upload_mismatched_pairs_26_2
```

Until then, a PR would also show the parent's commits. If the parent changes before it is merged, the rebase brings in the merged version. The merge commit can help whoever merges the parent forward: besides the browser test, `LocalFileUpload.test.ts` needs the selector `.pair-files`.

Trial merges of `47a6568343f`:

| With | Conflicts |
| --- | --- |
| `release_26.2` | None |
| `fetch_import_failures_26_2` (`e85cfeab9c8`) | None |
| `dev` (`f7bed96c7b2`) | `CollectionCreationConfig.vue` (imports) and its test. Both already come from the parent branch. Keep both sets of tests |

## Found on the way, not in this branch

- **Rule builder and sample sheets** also call datasets `forward` and `reverse` without sending the file name.
- **The paired list builder** could show the same hint for pairs made by hand.

## Checks

| Check | Result |
| --- | --- |
| Client tests of collections and upload | 413 pass, at the new head |
| `vue-tsc` | Passes at the new head |
| Prettier, ESLint, black, isort, ruff | Pass |
| mypy on the two changed Python files | No errors in them. One in a file that the branch doesn't change |
| API tests in `test_unprivileged_tools.py` | 31 pass |
| Browser tests in `test_upload_activity_collection.py` | All 4 pass with Playwright at the new head, and with Selenium at `47a6568343f` |
| The builder for a single pair, in a browser | Warning with swapped files, gone after **Swap**. One-off script |
| CWL tools | Not possible: this Galaxy refuses to create them. They read the file name from the same field as YAML tools |
| CI on the fork | Queued when this was written |

The performance step was skipped, as no query, endpoint or polling changed.

[Screenshots](screenshot_debrief.md)

<details><summary>Snapshot</summary>

```
created vault/repositories/galaxy/branches/active/upload_mismatched_pairs_26_2/differential-review/snapshots/20270102T074946Z-hardening-47a6568343fc.json
  hardening @ 47a6568343fc vs f17a45612f0 (merge-base f17a45612f02)
  since 20270102T052716Z-implementation-f5c71d561c78:
    commits: 1 same, 0 rebased, 2 changed, 3 new, 0 dropped
    hunks:   5 carried, 9 changed, 13 new, 2 dropped
```

</details>
