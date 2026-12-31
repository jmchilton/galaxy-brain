# Debrief

Recommendation: post. Prepared 2026-12-31 against `dev` `e5a2d71a4f2`.

## Reproduced

- `guessNameForPair`, run from `dev` and the 25.0, 25.1, 26.0 and 26.1 release branches, gives every name in the proposal's table. `release_26.2` has the same file as `dev`.
- `buildCollectionElements` from `dev` names two such pairs `.fastq` and `.fastq_1`.
- The builder's `.fasta` cell was seen in a browser on `release_26.2` (from [`raw.md`](raw.md), not rerun here).

## What changed from the raw draft

- It isn't limited to hand-made pairs in the builder: uploading a "List of Pairs" does it too, without showing the name first.
- Turning "Remove file extensions?" off doesn't help.
- With `>= 0` instead of `> 0`, the `.fasta` result would be empty and the fallback used, but `.fastq.gz` would still give `.fastq`. The proposal uses a leading-dot rule instead.
- Raw's open questions: the identifier should be both names joined (proposed, John's call); 25.0 to 26.2 are affected; `a1.fasta` and `ab.fasta` give `a`.

## Not verified

- The upload names in a browser.
- That duplicate names block creating the list: from reading `attemptCreate`.

## Left out of the proposal

- Names sharing a meaningless fragment: `tumor.fasta` and `treated.fasta` give `t`. Same function, but there is no clear rule for it.
- Dotfiles such as `.hidden_1.fq` would switch from `.hidden` to the longer joined name. Rare.
- The backend's `auto_pairing.py` has its own naming, used for workbooks. It strips extensions first, so it doesn't give an extension as the name.

## Review

One round. It corrected the menu names in the steps, made the fallback use the part of a URL after the last `/`, noted that the leading-dot rule also changes names like `.liver`, and added the single-pair builder. No duplicate or open fix was found.

## Labels

`kind/bug`, `area/dataset-collections` and `area/UI-UX`; all exist on GitHub.
