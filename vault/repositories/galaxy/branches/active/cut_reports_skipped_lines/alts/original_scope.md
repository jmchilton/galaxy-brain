# Original scope: message and help only

Branch [`cut_reports_skipped_lines_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/cut_reports_skipped_lines_alt_original_scope), head `5f5da90beac`, two commits on `dev`.

It prints the number of skipped lines, and adds two sentences to the help. The output and the version (1.0.2) stay the same. The [first scope evaluation](../earlier_drafts/1/scope_evaluation.md) recommended more.

The working branch adds to it:

- a setting for lines that start with `#`, with version 1.0.3,
- the fix for the lost last character of a file without a final line break,
- a simpler loop in the script.
