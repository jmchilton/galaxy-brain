# Upload form mixes up samples in a List of Pairs without a warning when the files aren't in order

With **Create a collection from these files** and **List of Pairs**, the upload form pairs the files by their place in the table, and says nothing when the names show that this is wrong.

| Files in the table, from top to bottom | The form makes | The list builder makes, from the same files |
| --- | --- | --- |
| R1 files added first:<br>`S1_R1`, `S2_R1`, `S1_R2`, `S2_R2` | ❌ **S1** = `S1_R1` + `S2_R1`<br>❌ **S2** = `S1_R2` + `S2_R2` | ✅ **S1** = `S1_R1` + `S1_R2`<br>✅ **S2** = `S2_R1` + `S2_R2` |
| **Name** sorted from Z to A:<br>`S2_2`, `S2_1`, `S1_2`, `S1_1` | ❌ **S2** = `S2_2` + `S2_1`<br>❌ **S1** = `S1_2` + `S1_1` | ✅ **S2** = `S2_1` + `S2_2`<br>✅ **S1** = `S1_1` + `S1_2` |
| Two files forgotten:<br>`S1_R1`, `S2_R1`, `S2_R2`, `S3_R1` | ❌ **S1** = `S1_R1` + `S2_R1`<br>❌ **S** = `S2_R2` + `S3_R1` | ✅ **S2** = `S2_R1` + `S2_R2`<br>✅ `S1_R1` and `S3_R1` stay unpaired |

Each pair is forward + reverse. All files end in `.fastq.gz`.

**The result looks right.** The list turns green with the expected number of pairs. In the first two rows even the pairs have the expected names, but S1 holds the forward reads of two samples, or has forward and reverse swapped. Not every name is this misleading: mixed pairs often get an odd one, such as `S` in the third row, and swapped files with `_R1` and `_R2` give `S1_R`.

**Afterwards, nothing shows which files went into a pair.** The datasets are called `forward` and `reverse`. For files from the computer, Galaxy doesn't keep the original name anywhere.

The form does say "Files will be paired consecutively", and **Pairing Preview** lists the pairs. But it shows a wrong pair just like a right one. With many samples, most pairs are out of sight in its small scrolling box. The only pairing problem that the form reports is an odd number of files.

From 26.2 on, this is the only upload form. The **Collection** tab of the old one opened the list builder, which pairs by name.

**To reproduce:**

1. Open **Upload** > **Upload from Computer** and add two files `S1_R1.fastq.gz` and `S2_R1.fastq.gz`. Then add `S1_R2.fastq.gz` and `S2_R2.fastq.gz`.
2. Switch on **Create a collection from these files**, enter a name, and set **Collection Type** to **List of Pairs**.
3. Click **Start** and look at the pairs in the new list.

<details><summary>Cause, and what was checked</summary>

- `buildPairedElements` in `client/src/utils/upload.ts` and the preview in `CollectionCreationConfig.vue` take items 1 and 2, 3 and 4, and so on. The names are only used to name the pair, with `guessNameForPair` from `pairing.ts`.
- The same function replaces the names of the files with `forward` and `reverse`.
- Files from a data library take another path, `buildCollectionElements` in `client/src/composables/upload/collectionElements.ts`. It pairs in the same way, but these datasets keep their names.
- The table comes from running the code of `release_26.2` that builds the request and the code that the list builders pair with. Both are the same in `dev`.
- The request for the second row was sent to a 26.2 server. The list was `ok`, with forward and reverse swapped and without the file names. With `created_from_basename` in the request, Galaxy kept them.
- In a browser, 26.2 rc1 showed the same with four files of which two had no partner.
- 26.0 and 26.1 pair in the same way, but there the form was an optional beta. In 26.0 the datasets still kept the names of their files.

</details>

## Context

- A follow-up to 🔀 #21855, which builds the list directly in the upload and since then names the datasets `forward` and `reverse`, and 🔀 #22787, which made this the only upload form.
- Related to 🎯 #24363 - since its fix in 26.2, a click on **Name** also changes the order of the pairs. Sorted from A to Z, most sets of files are paired right. Sorted from Z to A, every pair is swapped.

## Proposed Approach

Keep pairing by order, but mark the pairs that the names speak against, and keep the names of the files. The preview says above the list how many pairs look wrong, marks them, and suggests sorting by **Name** or looking for a missing file. **Start** still works, so nobody who chose the order on purpose is stopped.

<details><summary>Details</summary>

- **Two different messages:** "forward and reverse may be swapped" if the names would fit the other way round, and "these names don't belong together" otherwise.
- **The check** belongs in `pairing.ts` and uses its `COMMON_FILTERS` (`_1`/`_2`, `_R1`/`_R2`, `_F`/`_R`, `.1.fastq`/`.2.fastq`). A pair is fine if the names are equal once the first mark (such as `_1`) is removed from the forward name and the second (`_2`) from the reverse name. To avoid false alarms, the check has to try:
  - all four kinds of marks, not only the one guessed for the whole set. In `wt_Rep1_1` and `wt_Rep1_2`, `_R` is part of a word.
  - every place where a mark occurs, not only the first. In `s_12_1` and `s_12_2`, the first `_1` is part of the sample number.
- **No message if one of the names has no such mark**, such as `A_fwd` and `A_rev`, or `treated` and `control`. There, the order is all that Galaxy has.
- **Keeping the names:** the request can send `created_from_basename` for each file. `POST /api/tools/fetch` accepts it already, and the page with the dataset's details shows it as "Originally Created From a File Named". Tools that are described in CWL or YAML would then see the original file name instead of `forward`.
- **Missed mistakes:** with a number for the replicate and for the read, `wt_1_1` and `wt_2_1` look like a pair, to this check and to the list builder.
- **False alarms that remain:** in `donor_1_fwd` and `donor_1_rev`, or `treated_1` and `control_1`, `_1` is not the read, so the check would say that the names don't belong together. Adding `_fwd`/`_rev` to the check solves the first case, but not the second. This is why it must stay a hint that doesn't block **Start**.

</details>

## Alternative Approaches

Pairing by name right away would avoid most of these mistakes, but it changes which files end up together, and it is wrong for some names that work today. A warning can't make a list worse, and the other options can still be added to it.

<details><summary>Alternatives In Detail</summary>

### Alternative: Sort the files by name for a List of Pairs

<details><summary>Description</summary>

#### Details

Choosing **List of Pairs** sorts the table from A to Z.

#### Why the proposed approach is preferred

It fixes the first two rows of the table. It doesn't fix the third: one file without a partner still shifts all pairs after it. It also undoes an order that was chosen on purpose, and would still need the warning.

</details>

### Alternative: A "Pair by name" button

<details><summary>Description</summary>

#### Details

The button puts the files in the order that `autoPairWithCommonFilters` finds, with the files without a partner at the end.

#### Why the proposed approach is preferred

This is a good next step, as nothing changes until the button is clicked. But without a warning, people don't know that they need it. It also has to be connected to the tables of all five ways to add files.

</details>

### Alternative: Always pair by name, as the list builder does

<details><summary>Description</summary>

#### Details

The form uses `autoPairWithCommonFilters`, and falls back to the order if it finds nothing.

#### Why the proposed approach is preferred

- Files that were put together on purpose, such as `run1_R1` and `run9_R2`, could no longer be paired.
- It needs a place for files without a partner, and a way to pair them by hand. The list builder has both.
- It doesn't know `A_fwd`/`A_rev` or `A.1.fq.gz`/`A.2.fq.gz`, and finds no pairs in `wt_Rep1_1`, `wt_Rep1_2` or in `s_12_1`, `s_12_2`. The order works for these.
- It can pair two replicates: `wt_1_1`, `wt_2_1`, `wt_1_2`, `wt_2_2` give `wt_1_1` + `wt_2_1`.

</details>

</details>
