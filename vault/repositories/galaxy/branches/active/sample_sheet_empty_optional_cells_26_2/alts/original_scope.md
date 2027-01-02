# Original scope

[`sample_sheet_empty_optional_cells_26_2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/sample_sheet_empty_optional_cells_26_2_alt_original_scope), head `5b51132b33a`. It is the branch without its expansion.

It reads empty cells the same way, but not cells that are missing because a row of a text table ends early. In optional columns that accept empty text, such cells become `null` there and `""` on the branch.

It went through the first round of reviews and tests, which is in [`earlier_drafts/1`](../earlier_drafts/1/scope_evaluation.md).
