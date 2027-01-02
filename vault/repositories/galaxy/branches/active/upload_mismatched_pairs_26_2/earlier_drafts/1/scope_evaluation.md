**Recommendation: expand a little, with two things. (1) Name the pairs after the cleaned-up file names, so that files downloaded from Galaxy give `S1` and not `Galaxy-[S1.fastq]`. (2) Show the same warning in the builder for a single pair, which also pairs by order.**

Run via Opus 5.6 at medium effort.

Read at `4f1ea33bb2f`. The names of pairs below come from running the branch's functions. The rest was read, not tried in a browser.

| Scope | Answer |
| --- | --- |
| As implemented | Good, but stops just short of two neighbors |
| + Clean names for pairs | **Add** |
| + Warning in the single-pair builder | **Add** |
| + Warning in the paired list builder | Leave out. The closest call |
| + File names for numbered files in a flat list | Leave out |
| + No file name for pasted text | Leave out |
| + File names from the rule builder and sample sheets | Separate, if wanted |
| + Warn about more mistakes | Leave out |
| Smaller: only the warning, or only the file names | No |

## Possible Decompositions

The branch adds 287 lines, 178 of them in tests. It could be split like this, in any order:

| PR | Contains | Depends on |
| --- | --- | --- |
| 1. Keep the file names | `created_from_basename` in `upload.ts`, its client test and the API test | The parent branch |
| 2. Warn about doubtful pairs | `findPairProblem`, the preview, their tests and the browser test | The parent branch. The browser test also checks the file names, so that part belongs to PR 1 |

Of the additions, the clean names fit in either PR or alone. The single-pair builder needs PR 2.

## As implemented

The form warns about pairs that the file names speak against, and the datasets keep the names of their files.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers every row of the issue's table, and all five ways to add files, data libraries included</li><li>Never changes or blocks an upload</li><li>A mistake can still be found afterwards</li></ul> | <ul><li>The check cleans up the names, but the pair's name next to it doesn't</li><li>Another form with the same gap stays silent</li></ul> |

## Add: clean names for pairs

The upload removes `Galaxy5-[...]` and URL codes from the names of files, but pairs are named after the raw names. `buildPairedElements` and the preview should give `getPairNames` the cleaned-up names.

| Forward and reverse | Pair now | Pair then |
| --- | --- | --- |
| `Galaxy5-[S1_R1.fastq].fastqsanger`, `Galaxy6-[S1_R2.fastq].fastqsanger` | `Galaxy-[S1.fastq]` | `S1` |
| `my%20s_1.fq`, `my%20s_2.fq` | `my%20s` | `my s` |

| Pros | Cons |
| --- | --- |
| <ul><li>A few lines, and `getUploadName` from this branch does the work</li><li>The name becomes the sample's label in all later results</li><li>The warning, the kept file name and the pair's name then all use the same names</li></ul> | <ul><li>Changes the names of pairs that upload fine today. The [parent branch](../../../upload_list_unique_names_26_1/scope_evaluation.md) left it out for this reason</li></ul> |

<details><summary>Details</summary>

- Leave data library datasets alone. They are copied with their names as they are, and `getUploadName` already handles this.
- The form and the request must use the same names, or the preview will be wrong.
- Equal names are still numbered, because `getPairNames` does that last.
- This doesn't touch `.fastq` and `S`, which have their own issue.

</details>

## Add: warning in the single-pair builder

`PairCollectionCreator.vue` opens in the workflow run form, for an input that takes a pair. The first dataset clicked or uploaded there becomes forward and the second reverse. It then says "The Dataset Pair is ready to be created", even for `S1_R2` + `S1_R1`.

| Pros | Cons |
| --- | --- |
| <ul><li>The same gap, and the same check fits as it is</li><li>It already has a place for warnings (mixed formats) and a **Swap** button that fixes the mistake</li><li>Gives `findPairProblem` a second user, so it isn't only for one form</li></ul> | <ul><li>One more component and test, outside the issue</li><li>Both names are in view, so the mistake is easier to see than in the upload form</li></ul> |

<details><summary>Details</summary>

- Move the two texts (`PAIR_PROBLEMS`) next to `findPairProblem` and use them in both places.
- Put the warning in the existing chain of alerts, and keep **Create** enabled. If formats are mixed too, both should show.
- Use the dataset names as they are. Names without a mark, such as "Trim on data 3", get no message.
- Tests: swapped, mismatched, and gone after **Swap**.

</details>

## Leave out: warning in the paired list builder

Rows that were paired by hand, or that the builder paired wrongly (`wt_1_1` with `wt_2_1`), could show the same hint.

| Pros | Cons |
| --- | --- |
| <ul><li>Same check, and it would catch the builder's own mistakes</li></ul> | <ul><li>It pairs by name, so the issue's mistakes don't happen on their own</li><li>It shows both names in each row, with buttons to swap and unpair</li><li>Needs a place in the table's cells and a count for long lists</li><li>For `wt_1_1`, better pairing would be the real fix, on the client and the server</li></ul> |

## Leave out: file names for numbered files in a flat list

The third `quant.sf` is stored as `quant_2.sf`. `created_from_basename` could keep `quant.sf`.

| Pros | Cons |
| --- | --- |
| <ul><li>Same field, one line</li></ul> | <ul><li>The stored name still shows the original, and the form announces the number</li><li>YAML tools would see several files with the same name, instead of different ones</li></ul> |

## Leave out: no file name for pasted text

The dataset's page says "Originally Created From a File Named: Pasted Dataset 1", though there was no file.

| Pros | Cons |
| --- | --- |
| <ul><li>The page would be strictly right</li></ul> | <ul><li>Loses names that people typed, such as `S1_R1.fq`. Tools would see `forward` again</li><li>The name helps to tell which text went where</li></ul> |

## Separate: file names from the rule builder and sample sheets

Both also send links as `forward` and `reverse`, without the file name.

| Pros | Cons |
| --- | --- |
| <ul><li>YAML tools would see the file names there too</li></ul> | <ul><li>The user says which file is which, so there is nothing to warn about</li><li>The link is kept as the dataset's source, so the name isn't lost</li><li>Two more forms. Filling the field from the link on the server would be a better fix for all</li></ul> |

## Leave out: warn about more mistakes

The reviews list missed mistakes: `S1.R1` with `S2.R1`, files with different extensions, and `wt_R1_1` with `wt_R2_1`.

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer silent mistakes</li></ul> | <ul><li>Needs marks outside `COMMON_FILTERS`, a list of extensions, or guessing</li><li>Each rule risks false alarms, and the check is already the hardest part to read</li></ul> |

## Smaller: only the warning, or only the file names

| Pros | Cons |
| --- | --- |
| <ul><li>Less to review</li></ul> | <ul><li>Without the warning, people still don't notice</li><li>Without the file names, nobody can check a list afterwards</li></ul> |

## Not evaluated

Left to John: a "Pair by name" button, sorting or pairing by name, blocking the upload, changing `COMMON_FILTERS`, and refusing things on the server.
