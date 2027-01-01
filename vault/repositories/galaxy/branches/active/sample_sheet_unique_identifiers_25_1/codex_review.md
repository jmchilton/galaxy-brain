# Codex review

Run via gpt-6.2-sol at high effort, after the second re-scope (`68efd843c6d`, before late changes were folded in). Its command sandbox didn't start, so it read the diff and the changed files, and tried some names with a copy of the pairing code. Of seven findings, one is fixed and six are not. None is about the step that the re-scope removed. Earlier reviews: [first round](earlier_drafts/1/codex_review.md), [second round](earlier_drafts/2/codex_review.md), which also has a table of how well names are paired.

## Fixed

- **A pair's given name was lost if the pasted table had more columns after it.** Two links, a name and a further value were read as four files to pair. The first round fixed this only for tables with exactly three columns. The fault is old.

## Not fixed

- **Files without partners can still become a pair if their sample numbers are 1 and 2:** `sample_1_1`, `sample_2_1` and both files of `sample_3`. 25.1 does this too. The names alone don't tell whether `_1` and `_2` are samples or reads.
- **Links without a file extension whose name is only in the query,** such as `get?f=/s1/reads_1`, are no longer paired automatically. On 25.1 they were, but there a slash anywhere else in a query hid the file's name.
- **Folders that start with the name of the file in them,** such as `reads_1.fq-s1/reads_1.fq`, aren't seen as different folders. It only matters if the same file names are in several such folders.
- **Custom filters that match in different places of the two names,** such as `sample_R1` and `R2_sample`, no longer find pairs. The place has to count, or numbered samples are mixed up again.
- **Custom filters for the start of a number,** such as `^F1` for `F1003`, no longer match. This is the cost of `_1` not matching `_12`.
- **The message about repeated names shows links, and rows can share one.** It also shows the name. Found in each round.
