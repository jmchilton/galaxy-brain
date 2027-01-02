# Original scope

Branch `upload_mismatched_pairs_26_2_alt_original_scope`, head `690d57d6ee0`.

It warns about doubtful pairs in the upload form and keeps the file names, like the main branch. It doesn't have the two additions:

- Pairs of files downloaded from Galaxy still get names like `Galaxy-[S1.fastq]`.
- The builder for a single pair has no warning.

Its check is an older form that is harder to read. It also gives a false alarm for `sample_1_val_1` with `sample_1_val_2`.
