# Initial implementation debrief

Head `f5c71d561c7` on `release_26.2` (`6452a70cad8`). The branch's own work is the three commits after the merge commit `f17a45612f0`, which brings in [`upload_list_unique_names_26_1`](../upload_list_unique_names_26_1/index.md).

| Commit | What |
| --- | --- |
| `99bde614c19` | Baseline test: a YAML tool sees the file names of an uploaded pair |
| `dc9daef70ad` | The form sends `created_from_basename` for each file of a pair |
| `f5c71d561c7` | The form counts and marks pairs that the names speak against |

## The check

`findPairProblem` in `pairing.ts` splits both names at the marks of `COMMON_FILTERS` (`_1`, `_R1`, ...) and compares the parts one by one.

- **Fits:** the names differ only in their marks, with a forward mark against its reverse mark. Several marks can differ, as in `S1_R1_val_1` and `S1_R2_val_2` from Trim Galore.
- **Swapped:** the same, the other way round.
- **Doesn't fit:** both names have a mark, and the same text after the last one.
- **Nothing to say:** everything else.

It differs from the proposal in three ways:

- **A mark has to end a word,** so `_R` in `_Rep1` and `_1` in `_12` don't count.
- **Different text after the mark means no message.** This avoids the false alarm for `donor_1_fwd` and `donor_1_rev` without a new mark, and those for `patient_1_tumor` and `patient_1_normal` and for `wt_1.1.fq.gz` and `wt_1.2.fq.gz`.
- **A number before the last mark is a replicate.** `wt_1_1` with `wt_2_1` and `wt_1_R1` with `wt_2_R1` get a warning. The proposal counted them as missed.

Names are compared as the upload cleans them up, because files downloaded from Galaxy are called `Galaxy5-[S1_R1.fastq].fastqsanger`, with another number for each file.

## Tried in a browser

| | Before | With the branch |
| --- | --- | --- |
| R1 files first | No warning. S1 = `S1_R1` + `S2_R1`, file names gone | "2 of 2 may be wrong". Uploading still works, and the details show the file names |
| Two files missing | No warning | "2 of 2 may be wrong" |
| Six pairs sorted from Z to A | No warning | "6 of 6 may be wrong", each "may be swapped" |
| R1 files first, then sorted by **Name** | | No warning, right pairs |

## Tests

Client tests of the three changed files, the new API test, and all four browser tests in `test_upload_activity_collection.py` pass. `vue-tsc` and ESLint pass.

Tools described in CWL can't be tried: this Galaxy refuses to create them. They read the file name from the same field as YAML tools.

## Snapshot

Compared with the merge commit, so it shows only this branch's work.

```
created vault/repositories/galaxy/branches/active/upload_mismatched_pairs_26_2/differential-review/snapshots/20270102T052716Z-implementation-f5c71d561c78.json
  implementation @ f5c71d561c78 vs f17a45612f02 (merge-base f17a45612f02)
  first snapshot: 3 commits, 9 files, 16 hunks
```
