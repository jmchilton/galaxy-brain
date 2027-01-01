Run via gpt-6.2-sol at high effort.

# Codex review

This is the third review, after the second expansion. Codex made seven findings about `e57315180c4`. One is fixed. The others are left.

Codex's command sandbox doesn't start on this machine, so it got the diff and the complete changed files as input. It ran nothing.

| # | Finding | Verdict | What happened |
| --- | --- | --- | --- |
| 1 | Remove and Split Column(s) aren't checked for columns that don't exist. | True | **Left.** The server accepts them too, so the form should. |
| 2 | Without rows, a rule on a column that was removed is accepted. | True | **Fixed,** see the [review of the expansion](subagents/rescope_review_2.md). |
| 3 | Cells with only spaces: a rule can still make them, and those in pasted data become empty before the rules, so joining cells with a cell of one space loses the space. | True | **Left,** as in the [first](earlier_drafts/1/codex_review.md) and [second review](earlier_drafts/2/codex_review.md). It's on the list for John. |
| 4 | If an identifier column is empty in every row, no row is named. | On purpose | **Left.** With one row it says less than it could, but the column is named. |
| 5 | Old saved rules keep `error` and `warn` when they are saved again. | True | **Left.** Nothing reads them any more. |
| 6 | With existing datasets, rules that set a `null` URL make the click fail. | By reading, true on the base too | **Left.** Such a rule can only be typed in by hand. |
| 7 | If the type of a rule is misspelled in the source view, the list of rules can't be shown. | True, as on the base | **Left.** The button is now disabled, where the base froze with it enabled. |
