# Reviews during the polish

## The separator of text files

Run via Claude Opus 5.6 at high effort, in four rounds, the last on `ccf2c4adcc1`. Another subagent did this while it checked the PR description. It ran generated tables through the parsers of the base and of the branch.

1. **On `1481169a3e6`:** the branch asked for tabs first, then for the separator that comes first in the file. It misread some files that the base reads: with commas and one tab in every row, and with semicolons, a comma in the first title and one in every row. The first kind got wrong links in the rule-based import, without a message. *Fixed* in `b64a37cd549`.
2. **On `b64a37cd549`:** links with many commas, in a table with tabs and no header row, were cut. Before this commit they weren't. Files with uneven rows could be misread too. *Fixed* in `2dd59789d62`.
3. **On `2dd59789d62`:** with commas, and a title such as `Name; label`, the file was split at the semicolon. *Fixed* in `ccf2c4adcc1`: a separator with a space after it mostly belongs to a title.
4. **On `ccf2c4adcc1`:** nothing realistic is left. In 36,000 tables, nothing that the base reads is lost. One made-up case is accepted: `URI, Name, Notes a;b` is split at the semicolon if every row has one.

## The last two commits before the polish

Run via Claude Opus 5.6 at medium effort, on `44d7245e3e3`. Suggestions 1 and 4 were taken over in `1481169a3e6`, and the picture was taken again.

Nothing in the help leads to wrong data. One sentence lost a fact that users need: a header row must name all columns. I suggest a small rewording. The rest can stay.

The help now says:

> Paste one URI per line, or a table copied from a spreadsheet. A table can have a header row. Without one, its columns must be separated by tabs. The columns must be in this order: `URI | Element identifier | Condition`

### Findings

#### 1. The help no longer says that a header row needs all columns (small, worth a fix)

`c8619833c60` still said "A table needs these columns in this order". `44d7245e3e3` only speaks of the order. A user can take this as "leave out what you don't have". With a header row, such a table is refused, even if only an optional last column is missing. So is a header row with the user's own name for a column, such as `Day` for `Batch`. The message then says what is expected, so nothing is lost but time.

Suggested wording for the last sentence:

> The columns must be in this order, and a header row must name all of them:

Links and identifiers can have any title, so "name all of them" is still true. Without a header row, the last columns can be missing, and the sentence doesn't deny that.

#### 2. "Must be separated by tabs" is stricter than the code (leave it)

Without a header row, columns separated by spaces work too, if no cell has a space or is empty. In a sheet for single files and pairs, an empty second link can't be written with spaces: the name then moves into its place. So tabs are the right advice.

#### 3. The help suggests that any separator works with a header row (leave it)

This is true for tabs, commas and semicolons. It isn't for spaces or `|`, because "Element identifier" has a space itself. Both are refused with a message that names a column. A user who copies the red text with its `|`, and not the button's text, gets this message. The button copies tabs.

#### 4. The comment in `sampleSheetTable.ts` is right, but "these" is vague (optional)

"Without a header row they can't be told from commas in links, so these are kept." Here "these" are the separators, not the links. Clearer:

> Without a header row they can't be told from commas in links, so they stay part of the cells.

#### 5. The first screenshot has the old help (known)

`sample_sheet_table_other_columns.png` shows the text of `c8619833c60`. The screenshot debrief says so. Take it again before it is used in a PR.

### Is each sentence true?

I ran 60 small tables through `readSampleSheetTable`, and those that it sends on through the server's parser. The sheets had two columns of their own.

| Table | Single files | Pairs | Pairs or single files |
| --- | --- | --- | --- |
| One link per line | One sample per link | Goes to the pairing | Goes to the pairing |
| Tabs, with or without header row | Right | Right | Right, if the second link's cell is left empty for single files |
| Commas or semicolons, with header row | Right | Right | Right |
| Commas or semicolons, no header row | Each line is one link | Each line is one link, and goes to the pairing | The same |
| Comma and space, no header row | Cut at the spaces, commas stay in the cells | The same | The same |
| Spaces, with header row | Refused | Refused | Refused |
| Spaces, no header row | Right | Right | Wrong for single files: the values move one column to the left |
| Header row without the last column | Refused | Refused | Refused |
| No header row, without the last column | Accepted | Accepted | Accepted |

- **"Paste one URI per line, or a table copied from a spreadsheet":** true. Spreadsheets copy with tabs.
- **"A table can have a header row":** true.
- **"Without one, its columns must be separated by tabs":** right advice, see finding 2. It matters most for commas, where the sheet gets wrong links without an error.
- **"The columns must be in this order":** true. With a header row, another order of the sheet's own columns is refused. Swapped links can't be noticed.

### Does anything expect the old text?

No. In Galaxy's repository, only the component has this text. The tests and `navigation.yml` find the help's parts by `data-description`, which didn't change. No documentation quotes it.

**Dataset As Table** has no such help, so the advice about tabs is missing there. This was so before, and datasets with tables normally have tabs.
