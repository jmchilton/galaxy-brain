# Initial implementation debrief

Two commits on `dev` at `a6a05e651e6`, both in `tools/filters/`:

1. **Baseline test.** Cutting `c1,c2` from `test-data/test.vcf` (34 lines, 4 of them start with `#`, one of them the `#CHROM` line) gives 30 lines. It passes without the change.
2. **The change.** `cutWrapper.pl` counts the skipped lines and prints `Skipped 4 line(s) starting with #` on stdout, only if there are any. The test checks that line. The help says that lines starting with `#` are left out, and that quoted text is split where it contains the delimiter, so a CSV file should be converted to tabular first.

What the tool writes to its output doesn't change, and the version stays 1.0.2.

Checked with the script alone ([`reproduce.sh`](../../../issues_incubator/incubating/cut_drops_hash_lines/reproduce.sh)): the message appears for the two tables with such lines, not for the two without, and stderr stays empty.

The existing test data was enough, so no file was added.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/cut_reports_skipped_lines/differential-review/snapshots/20270102T131501Z-implementation-58d9fa4cb138.json
  implementation @ 58d9fa4cb138 vs origin/dev (merge-base a6a05e651e65)
  first snapshot: 2 commits, 2 files, 5 hunks
```
