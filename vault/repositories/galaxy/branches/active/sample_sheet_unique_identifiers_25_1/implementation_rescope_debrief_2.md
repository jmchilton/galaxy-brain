# Second re-scope debrief

The [second scope evaluation](earlier_drafts/2/scope_evaluation.md) recommended one more small expansion, and it's in. This is the second of two allowed expansions. The earlier state is kept as an [alt branch](alts/similar_names.md).

**Files are no longer paired if their names are only nearly the same.** When files were left over, Galaxy paired names that were 99% the same. The comparison could count letters twice, so `s11_1.fq` and `s1_2.fq` were a pair. If that used up all files, the sheet opened without showing the pairs, and nothing told the user that files were missing.

- It is a commit of its own (`c797e084859`), and can be dropped if John wants to keep the step.
- Four new tests fail without it: three kinds of names, and one that checks that the form shows the pairs.
- All names in the [table of results](earlier_drafts/2/codex_review.md) are paired as before.
- 3,000 files without partners took 3 seconds and now take 0.02.

One kind of right pair is lost: names of about 100 characters or more with the read in two places, such as `.../s5_R1/s5_R1.fastq.gz`. Shorter ones were never paired. Sample sheets only compare the file names, so only the list builders are affected, and the filters `_R1.*_R1` and `_R2.*_R2` still pair them. Simulations with many other kinds of names lost no right pair.
