# Review of the implementation

Run via Opus 5.6 at medium effort, on `f5c71d561c7`. It tried about 30 more pairs of names. Four of five findings led to changes.

## Fixed

- **False alarm for trimmed files.** `S1.R1_val_1.fq.gz` with `S1.R2_val_2.fq.gz`, and the same with `-R1` or `_fwd`, got a warning, because `_val_1` was the only known mark. The check now removes the `_val_1` that Trim Galore adds.
- **Mixed replicates were accepted.** `wt_1_R1` with `wt_2_R2`, and `wt_1_1` with `wt_2_2`, had no warning. Only one mark may differ now.
- **False alarm with a number after an unknown label,** as in `S1_fwd_1` with `S1_rev_1`. If the text contains `fwd`, `rev`, `forward`, `reverse`, `r1` or `read1`, the check stays silent.
- **Screen readers would be interrupted by each change.** The message is now a status, not an alert.

## Not changed

- **The kept name isn't always a file name.** It is the name in the table, which the user can change, and for pasted text `Pasted Dataset 1`. Tools see the same name for a single upload, so this is at least consistent.
- **Missed mistakes:** `S1.R1` with `S2.R1` (no known mark), `S1_R1.fastq.gz` with `S2_R2.fastq` (other extension), and `wt_R1_1` with `wt_R2_1` (could be reads or replicates).
- **Deferred files with a hash can be downloaded once more,** because Galaxy only reuses an earlier copy with the same file name. Negligible.

All five ways to add files show the warning, and each table can be sorted by **Name**.
