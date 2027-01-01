# Codex review

Run via gpt-6.2-sol at high effort, on `a9636bd5f4b`, after the re-scope. Its command sandbox didn't start again, so it only read the diff and eight source files. Of eight findings, the pairing one is fixed except for one kind of name, two more are fixed, and five are not. The [first round's review](../1/codex_review.md) had five others.

## Fixed

- **Files with the same names in several folders** were paired across folders, depending on their order: `s1/reads_1.fq` with `s2/reads_2.fq`. That's the wrong import from the issue again, and an old fault. Files in the same folder are paired first now, and the others after that.
- **`_1` matched the start of `_12`,** so `s_12_1.fq` and `s_22_1.fq` were still a pair if their other files were missing. A filter that ends in a digit now only matches whole numbers.
- **A slash in a link's query** could hide the name of a file without an extension.

When two ways to pair the files find equally many pairs, Galaxy now uses the one that finds the read in the same place of all names.

## How well it pairs now

Wrong pairs, on average over 200 random orders of the files:

| Names (`#` is the read) | 25.1 | This branch |
| --- | --- | --- |
| `sample_1_#` to `sample_24_#` | 11 of 24 | 0 |
| `day_1_rep_1_#` to `day_2_rep_3_#` | 6 of 6 | 0 |
| `s_1_#`, `s_2_#` | 1 of 2 | 0 |
| `2024_01_11_s_#` and two other dates | 2 of 3 | 0 |
| `reads_#_lane_1`, `reads_#_lane_2` | 0 | **2 of 2** |
| `reads_#_lane_1` to `reads_#_lane_3` | 0 | 0 |

Nine other kinds, such as Illumina lanes and `SRR` numbers, are right now too. Only the fifth row got worse: exactly two numbered lanes after the read look the same as two samples with two files each, and those are much more common.

Names such as `a_1001.fq` and `a_2001.fq` were a pair, and now need the filters `_1001` and `_2001`.

## Not fixed

- **Import goes ahead if the typed name is refused,** with the old name and a message. 26.2 with `fetch_import_failures_26_2` does the same.
- **Import is possible while a dropped sheet is still being read,** which takes a moment. Old.
- **One line with a single link in a table with names of pairs** makes Galaxy read the names as links. Old. The form warns that the lines have different lengths, and the wrong row is visible.
- **The message about repeated names** shows links, and rows can share one. It also shows the name.
- **The pairing step and the form each work out the pairs.** That's how 26.1 does it, where the commit is from.
