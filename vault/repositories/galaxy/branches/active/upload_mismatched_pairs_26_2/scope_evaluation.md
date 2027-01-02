**Recommendation: keep the scope as it is.** The branch covers every case in the issue and the one other place that pairs by order without a word. Nothing that is missing makes it wrong. One gap is worth a follow-up: for files downloaded from Galaxy, sorting by **Name** often doesn't fix the pairs.

Run via Opus 5.6 at medium effort.

Read at `35a23a7b827`, only the five commits after the merge `f17a45612f0`. Everything here comes from reading, nothing was run.

| Scope | Answer |
| --- | --- |
| As implemented | **Keep** |
| + Sort by the cleaned-up names | Follow-up, the best one |
| + Warning in the paired list builder | Follow-up, if wanted |
| + Warn about more mistakes | No |
| + File names from the rule builder and sample sheets | Separate |
| + Small changes to the kept file names | No |
| Smaller: without the clean names or the single-pair builder | No |
| Smaller: only the warning, or only the file names | No |

## Possible Decompositions

The branch adds 327 lines, 191 of them in tests. Its commits already follow these lines. All parts need the parent branch first.

| PR | Contains | Order |
| --- | --- | --- |
| 1. Clean names for pairs | `71c51a26357` | First |
| 2. Keep the file names | `99bde614c19`, `ed5f2f66d85` | After 1, as both change `buildPairedElements` and share a test |
| 3. Warn in the upload form | `86d9e2205be` | After 1, whose cleaned-up names it compares. Its browser test also checks the kept file names, so that part needs 2 |
| 4. Warn in the single-pair builder | `35a23a7b827` | After 3 |

Or two PRs: names (1 and 2), then warnings (3 and 4).

## As implemented

The upload form and the single-pair builder warn about pairs that the file names speak against. Uploaded pairs keep their file names and are named after the cleaned-up ones.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers all three rows of the issue's table, in all five ways to add files</li><li>Nothing is blocked, and no file changes its place</li><li>A mistake can still be found after the upload</li><li>One check and one set of messages for both forms</li></ul> | <ul><li>Some pairs get another name than before, such as `S1` instead of `Galaxy-[S1.fastq]`</li><li>The advice to sort doesn't help with all files, see the next section</li><li>A few false alarms and missed mistakes remain</li></ul> |

<details><summary>Do the two additions belong here?</summary>

- **Clean names:** yes. The preview now shows the pair's name next to a check that uses the cleaned-up names. Without this, the two would disagree.
- **Single-pair builder:** yes. It takes the first dataset as forward, and it called swapped files "ready to be created". Its **Swap** button fixes the pair at once. This costs 16 lines and a test.

</details>

## Follow-up: sort by the cleaned-up names

The warning says to sort by **Name**. The table sorts the names as they are on disk, so files downloaded from Galaxy are sorted by their number in the history, and as text. The sort could use `getUploadName` instead.

| Files, sorted by **Name** today | Pairs |
| --- | --- |
| `Galaxy5-[S1_R1.fq]`, `Galaxy6-[S2_R1.fq]`, `Galaxy7-[S1_R2.fq]`, `Galaxy8-[S2_R2.fq]` | Still mixed up |
| `Galaxy10-[S1_R2.fq]`, `Galaxy9-[S1_R1.fq]` | Swapped by the sorting |

| Pros | Cons |
| --- | --- |
| <ul><li>The advice would work for these files too</li><li>Small: the sorting already accepts a function for each column</li></ul> | <ul><li>Rows would no longer follow the names that the table shows</li><li>Changes the sorting of every upload, also without a collection</li></ul> |

<details><summary>Why it isn't needed now</summary>

- The warning is right and stays until the pairs fit, so nobody is told that a wrong pair is fine.
- The text also works in the common case of files from a sequencer or an archive.
- There is a way out: rename the files in the table, or add them in the right order.
- Showing the cleaned-up names in the table may be the better fix. That is a decision of its own.

</details>

## Follow-up: warning in the paired list builder

Pairs made by hand, or wrongly by the builder (`wt_1_1` with `wt_2_1`), could show the same hint.

| Pros | Cons |
| --- | --- |
| <ul><li>The same check, and a third place with the same answer</li></ul> | <ul><li>It pairs by name, so the issue's mistakes don't happen there</li><li>It shows both names in each row, and can swap and unpair</li><li>Needs a design for the table and for long lists</li><li>Better pairing would be the real fix, and the server shares those rules</li></ul> |

## No: warn about more mistakes

The reviews list missed mistakes, such as `S1_R1.fastq.gz` with `S2_R1.fastq`, and false alarms, such as `sample_R1` with `sample_2`.

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer silent mistakes</li></ul> | <ul><li>Every rule brings new false alarms, and people stop reading a hint that is often wrong</li><li>The check is already the hardest part to read</li><li>The known cases are rare names</li></ul> |

## Separate: file names from the rule builder and sample sheets

Both also name datasets `forward` and `reverse` without sending the file name.

| Pros | Cons |
| --- | --- |
| <ul><li>YAML tools would see the file names there too</li></ul> | <ul><li>There, people say which file is which, so this isn't the issue's mistake</li><li>The link is kept as the dataset's source</li><li>Taking the name from the link on the server would fix all forms at once</li></ul> |

## No: small changes to the kept file names

Two ideas: also keep the original name of a numbered file in a flat list (`quant_2.sf` was `quant.sf`), and keep no file name for pasted text.

| Pros | Cons |
| --- | --- |
| <ul><li>A few lines each</li></ul> | <ul><li>Flat list: YAML tools would get several files with one name. The dataset's name still shows the original</li><li>Pasted text: names that people typed would be lost</li></ul> |

## Smaller: without the clean names or the single-pair builder

This is the [original scope](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>No pair gets another name than before</li><li>One component less, and only the form from the issue</li></ul> | <ul><li>Pairs keep names like `Galaxy-[S1.fastq]`, which label all later results</li><li>One form warns about swapped files, and the other calls them ready</li></ul> |

## Smaller: only the warning, or only the file names

| Pros | Cons |
| --- | --- |
| <ul><li>Less to review</li></ul> | <ul><li>Without the warning, people don't notice the mistake</li><li>Without the file names, nobody can check a list afterwards</li></ul> |

## Not evaluated

Settled by the coordinator and open for John: a "Pair by name" button, sorting or pairing on its own, blocking the upload, changing `COMMON_FILTERS`, and the base branch.
