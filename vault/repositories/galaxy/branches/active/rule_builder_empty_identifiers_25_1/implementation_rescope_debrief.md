# Rescope debrief

The first scope evaluation ([earlier_drafts/1/scope_evaluation.md](earlier_drafts/1/scope_evaluation.md)) recommended a small expansion: check the other cells an import can't do without.

- **Collection name.** With merged cells in that column, the samples of several collections ended up together in one collection without a name, and nothing said so. It's the bug of the issue in another column.
- **Link, or FTP path.** An empty one was sent as `http://`, and Galaxy refused the whole import without naming the row. Galaxy's own workbook for paired or unpaired lists gives such a row when the optional second link is left empty. This is also checked when importing separate datasets.

Both use the check that was there already. It's one more commit, with tests. A row without a link is named by its identifiers or its name.

A [review](subagents/rescope_review_1.md) led to different advice in two cases:

- **Half of a pair has no link.** Filtering out the row leaves an incomplete pair, which Galaxy stores without a message. So the form warns about that and doesn't offer filtering as an equal choice.
- **No row has a collection name.** Filtering would leave nothing, so the form says to remove the Collection Name definition and enter a name.

Existing datasets with an empty collection name are refused too. The PR should say so.

Apply Rules, the parser and the API are unchanged, as before. The version without this is [alts/original_scope.md](alts/original_scope.md).

The evaluation also found that sample sheets lose a sample when two links end in the same file name. That is another form, so it isn't part of this branch. It needs its own issue.
