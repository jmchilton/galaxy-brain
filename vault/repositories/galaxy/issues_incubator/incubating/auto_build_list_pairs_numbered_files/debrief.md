# Debrief: Auto Build List pairs numbered files

Recommendation: post. It is one issue, about the choice of the builder. The two other parts of the finding are described below.

## Result

Checked on 2027-01-02:

| What | How | Where |
| --- | --- | --- |
| Both tables of the proposal: the type and elements in the request, and the warning | [reproduce_list_wizard.test.ts](reproduce_list_wizard.test.ts) opens the real wizard and clicks **Build**. The server and the grid are replaced | `release_26.2` (`11dcd0b704f`) and `dev` (`a6a05e651e6`, where the card has another attribute, `data-collection-type`) |
| The card for pairs is already chosen in **Advanced Build List** | Same test | Same |
| More names, also real reads | [reproduce_names.mjs](reproduce_names.mjs) with the pairing code of each release | 25.1, 26.0, 26.1, 26.2, `dev`: all the same |
| The rule in `ListWizard.vue` | Read | The same line in 25.0 to `dev` |
| The whole way in a browser | Run evidence in [raw.md](raw.md) | 26.2 rc1 |

Not run again on a real server. The request shows what gets built.

## Why a fifth?

**No reason is recorded.** The line came with the list wizard in `219796f049c` ([#19377](https://github.com/galaxyproject/galaxy/pull/19377), 25.0) and never changed. Neither the PR, its review, the commit nor a comment mentions it. The PR only says that the wizard shows pairs "if it looks paired". The later PRs about pairing (#20345, #20459, #22267, #22295, #25247) don't mention it either.

What it does: real reads are recognized even if most files have no partner. One pair among seven FASTQ files is enough. This is why the proposal leaves it alone and adds the type.

## The three parts of the finding

| Part | Result |
| --- | --- |
| The choice of the builder | **Right, and this issue.** The finding misses that the result changes with the number of files, and that `sample_10` is paired with `sample_20` |
| The list leaves out files without a partner | **Not a separate problem.** The page says it twice: "2 dataset(s) were not paired and will not be included in the resulting list of pairs" and "2 unmatched datasets, these should be either dismissed or paired off". For a list of pairs there is nothing else to do with them. What's missing is the way to a flat list, which is in the proposal |
| **An Existing Collection** doesn't offer the list and doesn't say why | **Right, but separate and small.** See below |

The finding also says that Galaxy hides all four files after **Build**. By the code it hides only those that are in the list, so the two left out stay visible in the history.

### An Existing Collection

`getCompatibleSourceTypes` in `SelectCollection.vue` offers a plain sample sheet only flat lists and other sample sheets. This is on purpose: other types broke the form ([#21206](https://github.com/galaxyproject/galaxy/issues/21206), fixed in `b1be7a05a22`). But the dialog doesn't say that it left something out. If no collection fits, it only says "No entries." One sentence with the accepted types would do. Read on `dev`, and seen in the browser run.

## Overlap

Nothing covers this. Searches on GitHub for the list wizard, automatic pairing, "Auto Build List" and replicates found no such issue. The nearest are #17360 (ideas for the old pair builder) and #21309 (the menu is missing for many files).

| Record | Overlap |
| --- | --- |
| [`sample_sheet_unique_identifiers_25_1`](../../../branches/active/sample_sheet_unique_identifiers_25_1/index.md) | Rewrites `pairing.ts`, and no longer pairs `sample_10` with `sample_20`, so `sample_1` to `sample_24` and `culture_01` to `culture_24` become flat lists. The other ❌ rows stay. It doesn't touch `ListWizard.vue` |
| [`upload_mismatched_pairs_26_2`](../../../branches/active/upload_mismatched_pairs_26_2/index.md) | Warns about wrong pairs in the upload form, where people choose the type. It also changes `pairing.ts`, but not how pairs are found |
| [`issue_25633_paired_names_narrow_26_2`](../../../branches/active/issue_25633_paired_names_narrow_26_2/index.md) | Changes `PairedOrUnpairedListCollectionCreator.vue`. Put the new link into `ListWizard.vue` to stay clear of it |
| `optional_pair_lone_files_25_1`, `upload_list_unique_names_26_1` | None: the rule builder, and names in the upload form |
| `selenium_paired_list_swapped_26_2` | None. Merged, a test only |

Only `ListWizard.vue` guesses the type. The sample sheet wizard pairs files only if the sheet takes pairs, and the run form knows the type.

## Choices for the implementer

1. **FASTQ only, or FASTA too?** I recommend FASTQ only, with the link for the rest. `contigs_1.fasta` and `contigs_2.fasta` are more often two samples.
2. **Does the link show even if all files have a partner?** I recommend yes. It is the only help for single-end replicates.
3. **Which release?** The oldest supported one with the problem is 25.1. I recommend `release_26.2`: it changes what a known button does, and people can get the right list today through **Advanced Build List**.

## Bug or enhancement?

I chose bug. Pairs were meant for data that "looks paired", and tables never are. Against it: the page shows the pairs before **Build**.

## Review

A fresh subagent checked the proposal against the code and #19377, clicked through the way to a flat list in the component, and edited the text. It found no duplicate and would post it. It added that two-digit names can be paired too (`culture_01` to `culture_24`), and settled when the link shows. I removed one sentence that had no source, about runs with a third file `_3`.

The proposed fix itself hasn't been tried.
