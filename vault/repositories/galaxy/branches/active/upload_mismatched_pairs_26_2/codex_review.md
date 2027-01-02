# Codex review

Codex read the five commits above the merge as text (head `ebca5c50e1c`). None of its seven findings led to a change.

**Real, but left as they are**

- **`sample_R1` with `sample_2`:** false alarm. Two files of one pair rarely use different styles.
- **`sample_val_1_R1` with `sample_val_2_R2`:** no warning, because `_val_1` counts as Trim Galore's mark. Samples are rarely called that.
- **`S1_R1.fastq.gz` with `S2_R1.fastq`:** no warning, because the text after the mark differs. This avoids false alarms such as `patient_1_tumor` with `patient_1_normal`.

**Wrong, or meant that way**

- **TypeScript error for `index`:** `vue-tsc` passes.
- **The builder for a single pair should use the kept file name:** the list of datasets in a history doesn't contain it.
- **`keep_name` is ignored for pairs:** the form sets it for plain lists only.
- **The preview shows the names before the clean-up:** these are the names in the table above it, so users can find the files.
