No refactoring of the base branch was performed, and the history stays as it is.

The branch is already pushed, and we don't force-push it, so its commits can't be put in another order. The first commit is a baseline: its tests pass on `release_26.2` and protect lists of links, pairs and freely worded titles.

If John wants a cleaner history before a PR, these parts stand on their own and could come first:

- **Finding the separator of a text file,** for both import forms (`_find_dialect` in `workbook_util.py`).
- **The first row that isn't blank,** and values right of a column, in the `ReadOnlyWorkbook` protocol.

The two [scope evaluations](scope_evaluation.md) list ways to split the branch into PRs.
