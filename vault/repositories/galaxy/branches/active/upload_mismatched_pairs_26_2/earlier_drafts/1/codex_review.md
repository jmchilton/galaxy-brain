# Codex review

Run via gpt-6.2-sol at high effort, on `f5c71d561c7`. Codex got the diff and the surrounding code as text, because its shell doesn't work on this machine.

Two of four findings led to changes.

## Fixed

- **`wt_1_R1` with `wt_2_R2` was accepted.** Only one mark may differ now.
- **False alarm for `donor_fwd_1` with `donor_rev_1`.** The check stays silent if the names contain such a label.

## Not changed

- **Swapped files with different extensions** (`S1_R2.fastq.gz`, `S1_R1.fastq`) get no warning. They are rare, and comparing names without their extension would need a list of extensions.
- **The kept name ignores `keep_name`.** This option is only set for flat lists, never for pairs.
