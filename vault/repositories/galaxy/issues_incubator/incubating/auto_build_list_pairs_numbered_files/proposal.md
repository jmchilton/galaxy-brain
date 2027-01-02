# Auto Build List turns numbered tables into forward and reverse pairs

**Auto Build List** can take files called `_1` and `_2` for paired reads, even if they are tables and the numbers count samples.

With tabular files in the history:

| Selected files | What **Auto Build List** makes | Warning |
| --- | --- | --- |
| `culture_1`, `culture_2`, `culture_3`, `culture_4` | ❌ A list with one pair, `culture_1` + `culture_2`. The other two are left out | "2 unmatched datasets" |
| `wt_1`, `wt_2`, `ko_1`, `ko_2` | ❌ A list with two pairs, `wt` and `ko` | None |
| `culture_01`, `culture_02`, `culture_03`, `culture_04` | ✅ A flat list of four | |

The number of files matters too:

| Selected files | What **Auto Build List** makes |
| --- | --- |
| `sample_1` to `sample_9` | ❌ A list with one pair. Seven files are left out |
| `sample_1` to `sample_12` | ✅ A flat list of 12 |
| `sample_1` to `sample_24` | ❌ A list with six pairs, such as `sample_10` + `sample_20`. Twelve files are left out |

In these pairs, one sample is called `forward` and the other `reverse`. A workflow that takes a sample sheet of single files accepts a flat list, but not a list of pairs.

**The page doesn't say how to get a flat list.** It says how many pairs it made, and offers to "configure auto-pairing" or to discard the files without a partner. To get a flat list, people have to go back to step 1, "What are you building?", and choose **Flat List**. **Advanced Build List** starts at that step, also with pairs already chosen.

**To reproduce:**

1. Put four small tables called `culture_1` to `culture_4` into a history.
2. Click **Select Items**, tick all four, and choose **Auto Build List**.
3. The page shows one pair and two files without a partner. Type a name and click **Build**.

<details><summary>Cause, and what was checked</summary>

`initialize` in `client/src/components/Collections/ListWizard.vue` pairs the files by name and then decides:

```js
if (countPaired.value * 2 > selectedItems.value.length * 0.2) {
    whichBuilder.value = "list:paired";
```

- Pairs are chosen if more than a fifth of the files have a partner. The datatype isn't looked at.
- `_1` and `_2` are matched anywhere in the name, so `sample_10` and `sample_20` both become `sample0`. Two-digit numbers don't always help: `culture_01` to `culture_24` gives five pairs.
- Both tables come from a component test that opens the wizard, clicks **Build** and reads the request, on `release_26.2` and `dev`.
- The rule is the same in 25.1, 26.0 and 26.1, and the pairing code gives the same result there for these names.
- In a browser, 26.2 rc1 showed the first row.

</details>

## Context

- **Auto Build List** came with 🔀 #19377 in 25.0. Before that, the menu had "Build Dataset List" and "Build List of Dataset Pairs", and people chose. The PR says: "Galaxy can look at the data and tell if it is paired (I think) so why does that need to be a choice". It doesn't explain the limit of a fifth.

## Proposed Approach

When choosing the builder, count two files as a pair only if both are FASTQ. Tables then get a flat list. Also show a link to the other builder, such as "Not pairs? Build a flat list of all 4 datasets", because the guess can still be wrong.

<details><summary>Details</summary>

- **Real paired reads are still recognized,** also if some files have no partner, because the limit of a fifth stays.
- **Which files are reads:** `fastq` and its subtypes, compressed or not, with `isSubType` of the datatypes mapper. If the type was left to Galaxy, it is `auto` until the upload has finished. Then the end of the name (`.fastq`, `.fq`, also with `.gz` or `.bz2`) can decide.
- **In the builder for pairs, the link is always there.** FASTQ files of single-end replicates, `wt_1.fastq` and `wt_2.fastq`, look exactly like paired reads, so only the link can help.
- **In the flat builder, it is there if the names look like pairs.** "These names look like pairs. Build a list of pairs" helps people with paired files of another type, such as FASTA.
- **Advanced Build List** uses the same guess for the card that is chosen at the start, so it changes too.

</details>

## Alternative Approaches

A stricter limit alone isn't enough, because in `wt_1`, `wt_2`, `ko_1`, `ko_2` every file has a partner. The datatype tells these tables from reads, and people still don't have to choose.

<details><summary>Alternatives In Detail</summary>

### Alternative: Choose pairs only if nearly all files have a partner

#### Why the proposed approach is preferred

It fixes `culture_1` to `culture_4`, but not two replicates for each condition. It also stops recognizing real reads if several files have no partner.

### Alternative: Ask each time

#### Why the proposed approach is preferred

**Advanced Build List** does this already. The point of **Auto Build List** is that most people don't have to choose.

### Alternative: Don't pair if the numbers go on

With `culture_3` beside `culture_1` and `culture_2`, the numbers count something.

#### Why the proposed approach is preferred

It would also help with FASTQ files, and can be added later. It doesn't help if there are exactly two replicates.

### Alternative: Only add the link

#### Why the proposed approach is preferred

It's the smallest change. But people have to notice that the guess is wrong, and with `wt` and `ko` there is no warning.

</details>
