# Rescope debrief

The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended three small additions, and all three were made in one commit. The form, the API and what is refused stayed as they were. The original scope is kept as an [alt branch](alts/original_scope.md).

1. **An empty title for the identifiers no longer hides extra columns in Excel files.** Galaxy stops reading titles at the first empty cell. With `Genome` after the sheet's own columns, the samples got the form's genome instead, without a message. Text files already worked.
2. **Text files with short rows are read.** Python's `Sniffer` gives up if the lines don't all have the same number of separators. This also hit Galaxy's own template saved with commas, because its instructions have commas. Now the first line decides then. Commas and semicolons only count if that line doesn't start with a link and no row is longer, as links and names can have them too.
3. **Unit tests for the rule-based import,** which reads text files with the same code. They cover a blank first row, a comma in every row of a tab-separated file, and short rows.

The [review afterwards](subagents/rescope_review.md) found that comma-separated pastes without a header row can't be told from lists of links with commas. The form no longer tries, and keeps the commas as part of the link. If such a table also has spaces, it's cut at these, as it was before this branch; with enough cells it then goes to the parser, and the sheet has wrong values that the user can see in the **URI** column. The help now says to use tabs without a header row. Uploads can have commas with and without a header row.

Left out, as the evaluation advised: reading Excel columns after an empty title further right, naming unknown columns (`workbook_header_words_26_2` does that), and pairs without their second link (`fetch_import_failures_26_2` does that).
