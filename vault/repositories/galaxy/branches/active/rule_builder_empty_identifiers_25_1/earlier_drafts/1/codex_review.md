Run via gpt-6.2-sol at high effort.

# Codex review

Codex made six findings about `838cb05c95a`. Two are fixed. Four are left, with reasons.

Codex's command sandbox doesn't start on this machine, so it got the diff, the complete changed files and ten files around them as input. It ran nothing.

| # | Finding | Verdict | What happened |
| --- | --- | --- | --- |
| 1 | After going back in the import wizard and uploading a workbook with an empty identifier, **Import** can stay enabled from the workbook before. The builder tells the wizard its first state only if it is valid. | Confirmed by reading | **Fixed:** the builder always tells its first state. |
| 2 | With "Datasets" chosen, list identifiers can still be mapped in the rule source. The import then makes a collection, but the identifiers weren't checked. | Confirmed by reading | **Fixed:** the check goes by the mapped identifier columns, as the import does. |
| 3 | Cells with only spaces become empty before the rules, in every column. A filter for cells of only spaces finds none. | True | **Left.** Such a filter is unlikely, and the emptiness filter now finds these cells. |
| 4 | If a *rule* makes an identifier of only spaces, the emptiness filter keeps the row. | True | **Left.** The filter must work like the one on the server (`rules_dsl.py`), which saved Apply Rules use. A filter with a regular expression works. |
| 5 | A rule that throws instead of returning an error, such as a prefix rule on a column that is gone, leaves the form as it was. | True, older than the branch | **Left.** It's about rules in general, not identifiers. |
| 6 | The message names only five rows and counts the rest. | On purpose | **Left.** A sheet with merged cells can have hundreds. Filtering or correcting works for all of them at once. |
