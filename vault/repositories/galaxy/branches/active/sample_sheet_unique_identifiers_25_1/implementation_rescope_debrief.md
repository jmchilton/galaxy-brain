# Re-scope debrief

The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended a modest expansion, and both parts are in. This is the first of two allowed expansions. The earlier state is kept as an [alt branch](alts/original_scope.md).

## Added

- **Automatic pairing no longer joins files of different samples.** `s_12_1.fq` was paired with `s_22_1.fq`, because Galaxy removed the first `_1` or `_2` from a name. This changes `pairing.ts`, which the forms for lists of pairs use too.
- **Import uses the value of a cell that is still open.** One property of the grid, the same as in `fetch_import_failures_26_2`. The browser test for repeated names now clicks **Import** without leaving the cell.

## How the pairing changed during review

The first version always tried the last `_1` or `_2`, and made names such as `reads_1_sample_12.fq` worse. The [review](subagents/rescope_review.md) and [Codex](earlier_drafts/2/codex_review.md) found this and more, so the final version works like this:

1. `_1` only matches a whole number, and not the start of `_12`.
2. Galaxy tries the first and the last match, and uses the one that pairs more files. If both pair the same number, it uses the one that finds the read in the same place of all names.
3. Files in the same folder are paired first.

Two old faults are gone as well: depending on the order of the files, pairs were missed, and files with the same names were paired across folders.

The [Codex review](earlier_drafts/2/codex_review.md) has a table of names with the results on 25.1 and here. One kind got worse: two numbered lanes or samples after the read, such as `reads_#_sample_1`. It also happens with more samples if files are missing and only 1 and 2 are complete, see the [third scope evaluation](scope_evaluation.md).
