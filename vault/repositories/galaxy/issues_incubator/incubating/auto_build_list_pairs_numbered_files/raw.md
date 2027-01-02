# Auto Build List makes a pair of culture_1 and culture_2

Finding 34 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2 rc1. Run evidence: [findings of exploration 10](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-10/findings.md) and its [screenshot](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-10/auto-build-list-makes-pairs.png).

- **Steps:** put four tabular files called `culture_1` to `culture_4` into a history, click **Select Items**, tick all four, and choose **Auto Build List**.
- **Seen:** the builder for a list of pairs. `culture_1` and `culture_2` are one pair called `culture`, and the other two are marked as unpaired. After **Build**, the list holds one pair. In a workflow that takes a sample sheet, **An Existing Collection** doesn't offer this list and doesn't say why.
- **Expected by the finding:** a list of four files, or a question whether these are pairs.
- **Cause given:** `ListWizard.vue` chooses pairs if more than a fifth of the files have a partner, and doesn't look at their type.
- **Fix suggested:** look for pairs only among files of reads, or only if nearly all files have a partner. Link to the flat list.
