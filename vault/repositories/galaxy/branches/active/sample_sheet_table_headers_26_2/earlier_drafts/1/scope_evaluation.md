**Recommendation: expand the scope slightly, by two small fixes in the parser and a test for the other form that uses it.** Nothing should be taken out.

1. **Excel: keep extra columns if the identifier's title is empty.** They are dropped without a message now. The same table as text keeps them.
2. **Text files: if Galaxy can't work out the separator, take it from the header row.** Uploads with short rows are refused now, though the same table can be pasted. So is Galaxy's own template when it is saved with commas.
3. **Unit tests for the rule-based import.** The branch changes how that form reads its sheets too, and no test covers it.

I expect about 20 lines of code, all in `workbook_util.py` and `sample_sheet_workbook.py`. The form, the API and the rule about what is refused stay as they are.

Run via Claude Opus 5.6, on `639955017e5`. I ran about 30 small tables through both parsers, as text and as Excel: on the base, on this branch, and on a trial merge with `workbook_header_words_26_2`. I also tried fixes 1 and 2 in a scratch copy. They worked, and the 179 existing unit tests of the two parsers passed. What I say about the client comes from reading.

## Possible decompositions

The branch adds about 450 lines of code and 550 of tests. This only lists the options. John decides later whether to split.

| Piece | Commits | Code added |
| --- | --- | --- |
| A. Reading text files and blank first rows, for both import forms | `db927f5e4ff`, part of `50fb5f99260` | about 80 |
| B. The header rule in the parser, and the API field | `98cf8594d3c`, rest of `50fb5f99260` | about 110 |
| C. The note in the sheet about a missing header row | part of `58e89fdbd67` | 16 |
| D. Pasted tables and datasets use the parser | rest of `58e89fdbd67`, `5b2574c94b4`, `e8e14578140`, `c1398f61b5e` | about 250 |

The tests go with their piece. The browser tests belong to D.

### Option 1: server first, two PRs

| Order | PR | Pieces |
| --- | --- | --- |
| 1 | Uploaded sample sheets are read by their header, or completely without one | A, B, C |
| 2 | Pasted tables and datasets are read like uploads | D |

- **PR 1 fixes the worst part,** the swapped values. It works with the old form, whose own check of pasted headers has the same rule.
- **PR 2 needs PR 1.** Until it lands, pasted tables and datasets still lose values.
- `58e89fdbd67` has to be split, as C is part of it.

### Option 2: three PRs

A, then B and C, then D. A also changes the rule-based import, so its reviewers see that in a PR of its own. But A alone fixes little, and `50fb5f99260` has to be split.

### Option 3: the swapped columns first

| Order | PR | Contains |
| --- | --- | --- |
| 1 | Refuse a header row with other columns | The header check from B |
| 2 | Read tables without a header row | The rest |

This is the smallest first PR. But it refuses every upload without a header row, and the second PR accepts them again. The commits don't divide this way either.

## As implemented

Uploads, pasted tables and datasets follow one rule. A header row must have the sheet's own columns. A table that starts with a link has no header row, keeps all its rows, and the form says how it was read.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the whole issue, for all three sources and for existing collections</li><li>One parser in place of two sets of rules</li><li>API clients are protected too</li></ul> | <ul><li>"All sources alike" isn't quite true yet: uploads with short rows are refused, pasted ones aren't</li><li>An empty title is allowed for the identifiers, but in Excel it costs the extra columns</li><li>Changes the rule-based import without a test there</li></ul> |

## Expand: an empty identifier title in Excel

The branch allows any title for the identifiers, also none. But in an Excel file Galaxy stops reading titles at the first empty cell, so the extra columns are lost. With `Genome` among them, the samples get the form's default genome.

**Recommended.**

| Pros | Cons |
| --- | --- |
| <ul><li>Metadata is lost without a message, which is what this issue is about</li><li>Text files already do it right</li><li>About five lines</li><li>No other branch fixes it: after a merge with `workbook_header_words_26_2`, its message doesn't name these columns either</li></ul> | <ul><li>Older than this branch</li><li>Rare</li></ul> |

<details><summary>How</summary>

Skip empty titles only within the sheet's own columns. `_read_extra_column_headers` knows how many there are. After them, still stop at the first empty title, see the [wider version](#expand-all-columns-after-an-empty-title-in-excel).

| `URI`, *empty*, `Condition`, `info` | Extra columns read |
| --- | --- |
| Text | `info` |
| Excel, now | none |
| Excel, with the fix | `info` |

</details>

## Expand: uploads with short rows, and templates saved with commas

Galaxy refuses a text file if its first lines don't all have the same number of separators. The message ends with "Could not determine delimiter". Two normal tables fail this way: those whose empty last cells were left out, and Galaxy's own template saved with commas, because its instructions have commas too.

**Recommended.**

| Pros | Cons |
| --- | --- |
| <ul><li>Makes the branch's promise true: the form fills up short rows of pasted tables, but not of uploads</li><li>The branch now reads pasted tables with commas, but not if they come from the template</li><li>Only affects files that are refused today</li><li>About ten lines, in a function that the branch already rewrites</li><li>Helps the rule-based import too</li></ul> | <ul><li>Not about headers, and nothing is lost without a message today</li><li>`import_checksum_columns_25_1` changes the code next to it, so the merge there needs care</li></ul> |

The evaluation of `workbook_header_words_26_2` left the template for an issue of its own, as that branch doesn't touch this function. This one does.

<details><summary>How</summary>

- **Only after the sniffer has failed,** take the first of tab, comma and semicolon that is in the first line that isn't blank.
- **Commas and semicolons only if that line doesn't start with a link.** Links can have commas. In my trial without this limit, a list with `https://example.org/a,1.fq` and `https://example.org/b2.fq` was accepted, and the first link was cut at the comma. Today that list is refused.
- **Cells that a short row lacks** have no value, like empty cells in Excel. Long text files already work this way, as only about the first 1,000 characters are checked. Whether a required column may be empty is another row of the findings table.
- **The form can keep filling up pasted rows.** It isn't needed for this fix.

</details>

## Expand: tests for the rule-based import

Both forms read files with the same code. In the rule-based import, a sheet with a blank first row now works, which was refused before. Files with tabs, and the same number of commas in every row, are now split at the tabs.

**Recommended,** with a line in the PR description. Two or three cases in `test_fetch_workbooks.py` are enough.

| Pros | Cons |
| --- | --- |
| <ul><li>Protects a change for users that no test notices</li><li>Tells reviewers that a second form is affected</li></ul> | <ul><li>None to speak of</li></ul> |

## Expand: name the columns that Galaxy doesn't know

With a header row, an extra column such as `Replicat` is ignored, and the form doesn't say so. Without one, this branch does warn about unused cells.

**Not here.** `workbook_header_words_26_2` does exactly this, in both forms. In the trial merge the parser reports `Replicat`, and the two notes never appear for the same table.

| Pros | Cons |
| --- | --- |
| <ul><li>Same kind of silent loss</li></ul> | <ul><li>Would be done twice, with a conflict</li><li>That branch is ready for final review</li></ul> |

Both branches should be in the same release. They conflict only in `SampleSheetGrid.vue`.

## Expand: all columns after an empty title in Excel

An empty column *after* the sheet's own columns also hides what follows it. The rule-based import has the same problem. It even refuses an Excel sheet whose first column is empty, while the same sheet as text works.

**Its own issue,** after `workbook_header_words_26_2`.

| Pros | Cons |
| --- | --- |
| <ul><li>Excel and text would agree everywhere</li></ul> | <ul><li>People also use an empty column to set notes apart. Reading them could break sheets that import today</li><li>Needs a decision: read these columns, or only name them?</li><li>Naming them needs the message of the other branch</li></ul> |

## Expand: the same rule for the rule-based import

Its parser finds columns by their titles, in any order.

**Nothing to do.**

| Question | Answer |
| --- | --- |
| Header row missing? | Refused with a message. I tried links with `url` and `name` in them as well, and none was taken for a title |
| Columns in another order? | Read correctly |
| Blank first rows? | Work with this branch |
| Unknown columns? | Ignored without a message. `workbook_header_words_26_2` fixes it |

| Pros | Cons |
| --- | --- |
| <ul><li>Reading sheets without a header row would be convenient</li></ul> | <ul><li>This form has no fixed columns, so Galaxy can't know what the cells are</li><li>Nothing is lost today</li></ul> |

## Expand: pairs without their second link

Such a pair gets into the sheet, and **Import** then does nothing that the user can see.

**Not here.** `fetch_import_failures_26_2` names the rows that lack a link, and lets users add it in the sheet.

| Pros | Cons |
| --- | --- |
| <ul><li>The parser could refuse it earlier, with the row number</li></ul> | <ul><li>Refusing would take away the chance to add the link in the sheet</li><li>Has nothing to do with the header row</li></ul> |

## Alternative: put columns in order by their names

If all names are there, Galaxy could sort the columns instead of refusing the table.

**Not now.** It can be added later without refusing anything that works.

| Pros | Cons |
| --- | --- |
| <ul><li>Friendlier, and just as safe for the sheet's own columns</li></ul> | <ul><li>Links and identifiers can have any title, so their order would still matter</li><li>Changes a decision that goes to John</li></ul> |

## Contract: only the header check

Refuse wrong headers, and leave tables without a header row, pasted tables and datasets as they are.

**No.**

| Pros | Cons |
| --- | --- |
| <ul><li>Under 100 lines of code</li><li>Fixes the swapped values</li></ul> | <ul><li>Uploads still lose their first sample, and the other sources all their values</li><li>Each source keeps its own rules, which caused the issue</li></ul> |

## Contract: no comma-separated pastes

Take out `e8e14578140`, which came from the Codex review.

**No.**

| Pros | Cons |
| --- | --- |
| <ul><li>About 40 lines less, and no guessing whether commas belong to links</li></ul> | <ul><li>A comma-separated dataset would be refused, though its upload works</li></ul> |

## Smaller points from the reviews

| Point | Why not |
| --- | --- |
| A header that lacks only the last columns is refused | Part of the decisions for John. He should know that it also affects optional columns. If one is added at the end of a workflow's sheet, templates downloaded before are refused, though they import today |
| An empty identifier title is refused if the sheet has no columns of its own | It gives a message. In such a table, a missing column and a missing title can look the same |
| An unused cell with the same text as Galaxy's instructions isn't mentioned | Rare, and the alternative is a false warning for every template |
| An identifier with `://` sends pasted pairs to automatic pairing | So it was before. Any change risks lists of links that work |
| Cells in single quotes can join rows | So it was for uploads. Needs a look at all quoting, not one more special case |
| Files with commas, and the same number of tabs in every row | Much rarer than the reverse, which the branch fixes |
| The server has no size limit for sample sheets, only the form has | Not about this issue. A limit needs a number that fits the form's 10 MB, as the rule-based import counts the encoded file |
