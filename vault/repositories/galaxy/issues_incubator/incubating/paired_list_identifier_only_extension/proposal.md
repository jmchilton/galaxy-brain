# Pairing two datasets with unrelated names calls the pair ".fasta" or ".fastq"

When two datasets share nothing in their names but the extension, Galaxy names their pair after the extension.

| Forward | Reverse | Pair is named | With "Remove file extensions?" off |
| --- | --- | --- | --- |
| `treated.fasta` | `control.fasta` | ❌ `.fasta` | ❌ `.fasta` |
| `treated.fastq.gz` | `control.fastq.gz` | ❌ `.fastq` | ❌ `.fastq.gz` |
| `treated.sorted.bam` | `control.sorted.bam` | ❌ `.sorted` | ❌ `.sorted.bam` |
| `treated` | `control` | ✅ `treated_and_control` | ✅ `treated_and_control` |

The name becomes the pair's list identifier, which labels the sample in the collection and in the outputs of tools run over it. `.fasta` says nothing about which sample it is, and removing extensions is on by default.

- **Paired list builder:** the name can be edited before creating the list. Two such pairs get the same name, and the list can't be created until one is renamed.
- **Uploading files as a "List of Pairs":** the names aren't shown before the upload. `treated.fastq`, `control.fastq`, `liver.fastq` and `kidney.fastq` become pairs named `.fastq` and `.fastq_1`.

**To reproduce:**

1. Paste two datasets named `treated.fasta` and `control.fasta`.
2. Select both in the history and choose **Advanced Build List** from the selection menu, then **List of Paired Datasets** > **Next** > **Next**.
3. Click the link icon on each of the two rows to pair them. The **List Identifier** cell reads `.fasta`.

<details><summary>Why it happens</summary>

`_guessNameForPair` in `client/src/components/Collections/pairing.ts` joins the common start and the common end of the two names. Here that is only the extension.

It then removes an extension only when something comes before it (`lastDotIndex > 0`), so `.fasta` is kept. The function has a fallback, `<forward>_and_<reverse>`, but only uses it when the result is empty.

</details>

<details><summary>What was checked, and on which version</summary>

- The builder was seen in a browser on `release_26.2`, with two other `.fasta` names that share nothing else.
- The names in the table come from running `guessNameForPair` from `dev` (`e5a2d71a4f2`). `release_25.0` to `release_26.2` give the same names.
- The upload names come from running `buildCollectionElements` from `dev`, not from an upload in a browser.
- That two pairs with the same name block the list comes from reading the code.

</details>

## Context

Bug discovered while working on 🌿[issue_25633_paired_names_narrow_26_2](https://github.com/jmchilton/galaxy/tree/issue_25633_paired_names_narrow_26_2), a fix for 🎯 #25633, which is about the same builder but has a different cause.

## Proposed Approach

When the names have only an extension in common, use the existing fallback, and make it respect "Remove file extensions?". The first row would then be `treated_and_control`, or `treated.fasta_and_control.fasta` with the option off.

<details><summary>Details</summary>

- Treat a common part that starts with a dot as only an extension. This covers every ❌ row, including `.fastq.gz` and `.sorted.bam`. It also catches names like `1.liver.fastq` and `2.liver.fastq`, now `.liver`, which would become `1.liver_and_2.liver`: longer, but clear.
- Check this after the URL prefix is removed. In the fallback, use only the part of each name after its last `/`, or datasets named by URL would get both full URLs in their pair's name.
- The fallback currently keeps extensions even when the option is on: `treated.fasta` and `control.fastq` give `treated.fasta_and_control.fastq`. That would become `treated_and_control`.
- The builder and both upload paths call the same function, so one fix covers them. It also covers the single-pair builder, which suggests the collection's name this way. `pairing.test.ts` needs cases for the rows above.

</details>

## Alternative Approaches

The pair could take the forward dataset's name, or be left for the user to name. We prefer joining both names because Galaxy already does that when the names share nothing at all, and it also works for uploads.

<details><summary>Alternatives In Detail</summary>

### Alternative: Use the forward dataset's name

<details><summary>Description</summary>

#### Details

The first row would be `treated`.

#### Why the proposed approach is preferred

It is shorter, but it hides that the reverse dataset has an unrelated name, which may mean the wrong two were paired.

</details>

### Alternative: Leave the identifier empty

<details><summary>Description</summary>

#### Details

The builder would ask the user for a name before creating the list.

#### Why the proposed approach is preferred

It adds a step for every such pair, and uploading a list of pairs has no place to ask.

</details>

</details>
