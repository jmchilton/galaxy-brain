Fix samples getting mixed up without a word in the upload form - with **List of Pairs**, it now warns when the file names suggest that a pair is wrong.

The form pairs files by their order in the table. If the forward files are added first, each "pair" holds two samples. The list still turned green, its pairs had the expected names, and the datasets were only called `forward` and `reverse`.

| Before | Now |
| --- | --- |
| ![Wrong pairs, no warning](screenshots/before_r1_first.png) | ![Both pairs are marked](screenshots/upload_list_paired_doubtful.png) |

| Files, from top to bottom | Pairs | The form now says |
| --- | --- | --- |
| Forward files first: `S1_R1`, `S2_R1`, `S1_R2`, `S2_R2` | `S1_R1` + `S2_R1`<br>`S1_R2` + `S2_R2` | ⚠️ These files may not belong together. |
| Sorted from Z to A: `S2_2`, `S2_1`, `S1_2`, `S1_1` | `S2_2` + `S2_1`<br>`S1_2` + `S1_1` | ⚠️ Forward and reverse may be swapped. |
| Two files forgotten: `S1_R1`, `S2_R1`, `S2_R2`, `S3_R1` | `S1_R1` + `S2_R1`<br>`S2_R2` + `S3_R1` | ⚠️ These files may not belong together. |
| In order: `S1_R1`, `S1_R2`, `S2_R1`, `S2_R2` | `S1_R1` + `S1_R2`<br>`S2_R1` + `S2_R2` | Nothing, as before |

If only the order is wrong, a click on **Name** usually fixes the pairs, and the warning goes away.

***It is a hint and never blocks the upload.*** **Start** works as before. The names can be misleading, and some people choose the order on purpose.

***Files are still paired by their order,*** and no file changes its place. The builder for lists of pairs from the history doesn't change.

***No warning doesn't mean that the pairs are right.*** The check only knows the marks that Galaxy's list builders know: `_1`/`_2`, `_R1`/`_R2`, `_F`/`_R` and `.1.fastq`/`.2.fastq`. It stays silent when the names don't say which reads a file holds.

<details><summary>What it misses, and where it is wrong</summary>

| Pair | The form says | |
| --- | --- | --- |
| `A_fwd.fq` + `B_fwd.fq`, `S1.R1.fq` + `S2.R1.fq` | Nothing | ❌ missed, unknown marks |
| `S1_R1.fastq.gz` + `S2_R2.fastq` | Nothing | ❌ missed, the text after `_R1` and `_R2` differs |
| `wt_R1_1.fq` + `wt_R2_1.fq` | Nothing | ❌ missed if `R1` and `R2` are replicates |
| `treated_1.bam` + `control_1.bam` | These files may not belong together. | ⚠️ false alarm if they belong together, as `_1` looks like a forward read |
| `sample_R1.fq` + `sample_2.fq` | These files may not belong together. | ⚠️ false alarm, two styles in one pair |
| `S1_R1_1.fq` + `S1_R2_2.fq` | These files may not belong together. | ⚠️ false alarm, two marks change at once |
| `left_1.fq` + `right_1.fq` | These files may not belong together. | ⚠️ false alarm, the label comes first |
| `Galaxy5-[S1_R1.fq].fq` + `Galaxy6-[S1_R2.fq].fq`, from a data library or in the builder for a single pair | These files may not belong together. | ⚠️ false alarm, only uploads clean up these names |

These are examples, not a full list.

**Files downloaded from Galaxy can stay mixed up after sorting by Name.** The table sorts the full names, so `Galaxy5-[S1_R1.fq]`, `Galaxy6-[S2_R1.fq]`, `Galaxy7-[S1_R2.fq]` and `Galaxy8-[S2_R2.fq]` keep the order of their numbers. The warning stays until the pairs fit. The files can be renamed in the table, or added in the right order.

</details>

## Also in this PR

- **The file names in a list of pairs are kept.** The details of a `forward` or `reverse` dataset now show which file it came from. Before, if the file was from your computer, Galaxy didn't keep its name anywhere.
- **Pairs of files downloaded from Galaxy get clean names.** `Galaxy5-[S1_R1.fastq].fastqsanger` and `Galaxy6-[S1_R2.fastq].fastqsanger` become `S1`, not `Galaxy-[S1.fastq]`.
- **The builder for a single pair shows the same warning.** It called swapped files "ready to be created".
- **The table of files stays in sight.** In a low window, the settings of the collection left no room for the table that people are told to sort. Now the whole list scrolls, and a new row for pasted text is scrolled into view.

<details><summary>The builder for a single pair, and the low window</summary>

![The builder warns about swapped files, next to the Swap button](screenshots/pair_builder_swapped.png)

In a window 800 pixels high:

| Before | Now |
| --- | --- |
| ![No table](screenshots/low_window_before.png) | ![The table keeps its header and two rows](screenshots/low_window_after.png) |

In a window 1000 pixels high, nothing moves, in all five ways to add files. Without a collection, the change only shows below about 670 pixels: the table keeps its first rows, and the buttons under it need scrolling.

</details>

<details><summary>What keeping the file names changes</summary>

- The form sends the name as `created_from_basename`, which `POST /api/tools/fetch` already accepts.
- Tools described in YAML or CWL now see the file name of an uploaded pair, not `forward`. A test covers this for YAML. Reading the code, a deferred file that is only fetched for the job should still show `forward`.
- The name is the one in the table, which can be edited, after the usual clean-up: `Galaxy5-[S1_R1.fastq].fastqsanger` is kept as `S1_R1.fastq`. Pasted text has "Pasted Dataset 1".
- Deferred files with a checksum may be downloaded once more, because Galaxy also compares this name when it looks for an earlier copy.
- Datasets from a data library are copied and keep their own names, so nothing changes for them.

</details>

## Merge Forward Advice

This will conflict in `dev`, but the conflicts are small and easy to resolve: the imports of `CollectionCreationConfig.vue`, and its test file. Most of it comes from the branch this builds on.

<details><summary>Advice for the merge</summary>

- **Component:** keep `dev`'s new form components, and the `GAlert` and the name functions of this branch. `FileItem` isn't needed any more.
- **Tests:** keep the tests of both sides in one file, with one set of imports and helpers. The files in `dev`'s tests need an `uploadMode`.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). Only the client changes. Lists uploaded with it keep their file names and the cleaner names of their pairs.

## Context

Builds on 🌿[upload_list_unique_names_26_1](https://github.com/jmchilton/galaxy/tree/upload_list_unique_names_26_1), which shows the names of the pairs in the form, and has to be merged first. Follow-up to 🔀 #21855, which builds the list during the upload, and 🔀 #22787, which made this the only upload form. Alternative kept on 🌿[upload_mismatched_pairs_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/upload_mismatched_pairs_26_2_alt_original_scope) - without the clean names, and without the warning in the builder for a single pair. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

The first five came before the changes that keep the table of files in sight. Those had their own [review](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/subagents/styles_review/), and were measured in a browser in all five ways to add files.

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one expansion.</summary>

The expansion added the clean names of pairs and the warning in the builder for a single pair. Left out: sorting by the clean names, which is the best follow-up, and warnings about more mistakes, which would bring new false alarms. The styles that keep the table in sight came later.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/scope_evaluation/). Run via Opus 5.6 at medium effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Approved after one fix.</summary>

The preview now works out the clean name of each file once, and uses it for the name of the pair and for the check.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/thermo_nuclear_review/). Run via Opus 5.6 at medium effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Ten small breaks in the new code were each noticed by exactly one test.</summary>

Two component tests got simpler, and a test id that nothing used is gone. The browser test uploads four files in the wrong order, sorts them, and compares the stored pairs, contents and file names.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/test_challenges_debrief/). Run via Opus 5.6 at medium effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>None of its seven findings led to a change.</summary>

Three are real and left as they are: one false alarm and two misses with unusual names. The others were wrong or about something done on purpose.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/codex_review/).

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring was needed.</summary>

The baseline test for file names in YAML tools comes first.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/baseline_refactor/). Run via Opus 5.6 at medium effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? Pairs that look wrong now get a warning, but the upload can still start; when an upload fails, the messages are the same as before.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check which file names get a warning, the texts that users see, and the names in the request.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `99bde614c19` has only an API test and comes first.
- [x] Are the comments free of excess archeology? Yes, they describe the code as it is now.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_mismatched_pairs_26_2/pr_checklist/). Run via Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Make four small text files: `S1_R1.txt`, `S2_R1.txt`, `S1_R2.txt` and `S2_R2.txt`.
2. Open **Upload** > **Upload from Computer**. Add `S1_R1.txt` and `S2_R1.txt`, then the other two.
3. Turn on **Create a collection from these files**, type a name, and set **Collection Type** to **List of Pairs**. The form says "Check your pairs: 2 of 2 may be wrong."
4. Click **Name** above the table. The warning goes away.
5. Click **Start**. In the list, open `S1` and the details of `forward`. They show "Originally Created From a File Named" `S1_R1.txt`.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
