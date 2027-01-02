Run via Claude Opus at high effort. It ran about 45 tables through the old and the new parser, and 3,910 generated tables through the client's functions and the new parser. I acted on seven of its nine findings, in `50fb5f99260` and `5b2574c94b4`.

**Not acted on, and why:**

- **Comma-separated pastes and datasets** (finding 4) were left at first. The Codex review raised them again, and with a header row they are now read like uploads, see [codex_review.md](../earlier_drafts/1/codex_review.md) and [rescope_review.md](rescope_review.md).
- **A header that only lacks columns at the end** (finding 5) is refused. It loaded before as an upload. This is the decision for all sources, and goes to John as a question.
- **An empty title for the identifiers in a sheet without own columns** (finding 5) is refused too. In a text file it can't be told apart from a list that has no identifiers.
- **Cells in single quotes:** if one cell is quoted (`'a'`) and another only starts with such a quote, rows can still be joined. Uploads always did this.

<details><summary>The review</summary>

### Should fix

1. **Automatic pairing breaks for some lists of links.** `isUrl` doesn't know `s3://` and `gs://`, so the third link of a row with four became the name of a sample and the fourth was lost. Pairs with empty cells after them weren't paired anymore. *Fixed:* one function, `sampleSheetTableKind`, decides how a table is read, and takes every cell with `://` for a link.
2. **Uploads with a blank first row were refused.** Pasted tables and datasets accept them. *Fixed:* the first row that isn't blank counts as the first row, for the extra columns too.
3. **Comma-separated files with a tab in the first line couldn't be read.** *Fixed:* tabs are tried first, then the other separators.
4. **Comma-separated pastes and datasets without a header** still lose their values.

### Decide

5. **Headers that only lack columns at the end** are refused, but the same table without a header is accepted.
6. **Unused cells after a gap** weren't mentioned. *Fixed:* all cells to the right count, except the instructions of Galaxy's own template.

### Low

7. **An opening quote without a closing one** hid the samples after it, which was new for pastes without a header and for datasets. *Fixed:* such cells are quoted before they are sent.
8. **A table of single files in a sheet of pairs** had names in the column of the second link. *Fixed:* without a header row it is refused, and the message names the cell and the column.
9. **The header was looked for in four places,** each time over all cells of an Excel file. *Fixed:* the first row is found once, and looking at it costs nothing after that.

Checked without a finding: overlapping requests in `useSampleSheetTable.ts`, client and server agreeing on whether there is a header, sheets for an existing collection, and whether the tests became weaker.

</details>
