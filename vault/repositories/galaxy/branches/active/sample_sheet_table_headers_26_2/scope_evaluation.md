**Recommendation: keep the scope as it is.** Don't expand it and don't take anything out.
Run via Claude Opus 5.6 at high effort.

The branch now does what the issue asks, for all three sources. The three additions from the [first evaluation](earlier_drafts/1/scope_evaluation.md) closed the gaps that I would have asked about. What is left is rare, gives a message, can be seen in the sheet, or belongs to another branch.

**One sentence in the form should be corrected here.** This branch wrote it, and it promises too much. The help above the paste box says that a table needs its columns in this order, "with or without the header row". For a table with commas and no header row that isn't true. Adding "Without the header row, separate the columns with tabs." is enough. It changes only text, so it needs no new round of hardening.

**A warning about commas is a follow-up,** see [below](#expand-a-warning-about-commas-without-a-header-row).

This is about `435f5d5a563`. The commit after it, `a7c25d17bd1`, only changes tests. I ran 20 small tables through the parsers of the base and of this branch, and nine of them through the form's function first. I ran trial merges with four neighbouring branches. What I say about the rest of the form comes from reading.

## Possible decompositions

The branch adds about 480 lines of code, 12 generated lines and about 650 lines of tests. This only lists the options. John decides later whether to split. I didn't build any of the parts.

| Piece | Commits | Code added |
| --- | --- | --- |
| A. Reading text files, blank first rows and empty titles, for both import forms | `db927f5e4ff`, part of `50fb5f99260`, `0fade72afca`, parser part of `1df373a8bd3`, `4d8143b57af` | about 95 |
| B. The header rule in the parser, and the API field | `98cf8594d3c`, rest of `50fb5f99260`, `4c8dd75ce2b` | about 130 |
| C. The note in the sheet about a missing header row | part of `58e89fdbd67` | about 15 |
| D. Pasted tables and datasets use the parser | rest of `58e89fdbd67`, `5b2574c94b4`, `e8e14578140`, `c1398f61b5e`, `e2986ebe72b`, `d27efbb5b33`, `c75dfddc4f1`, form part of `1df373a8bd3`, `435f5d5a563` | about 240 |

The tests go with their piece, and the browser tests belong to D. Three commits mix pieces: `50fb5f99260`, `58e89fdbd67` and `1df373a8bd3`.

### Option 1: server first, two PRs

| Order | PR | Pieces |
| --- | --- | --- |
| 1 | Uploaded sample sheets are read by their header, or completely without one | A, B, C |
| 2 | Pasted tables and datasets are read like uploads | D |

- **PR 1 fixes the worst part,** the swapped values. The old form already checks pasted headers with the same rule.
- **PR 2 needs PR 1.** Until it lands, pasted tables and datasets without a header row still lose values.
- This is the most natural split. Python and client code are almost apart.

### Option 2: three PRs

| Order | PR | Pieces |
| --- | --- | --- |
| 1 | Read more text files in both import forms | A |
| 2 | Uploaded sample sheets are read by their header, or completely without one | B, C |
| 3 | Pasted tables and datasets are read like uploads | D |

- **A is worth more on its own than in the first evaluation.** It now also reads files with short rows, and Galaxy's template saved with commas.
- Reviewers see the change to the rule-based import in a PR of its own.
- B builds on A, as both need the first row that isn't blank.

### Option 3: the swapped columns first

| Order | PR | Contains |
| --- | --- | --- |
| 1 | Refuse a header row with other columns | The header check from B |
| 2 | Read tables without a header row | The rest |

This is the smallest first PR. But it refuses every upload without a header row, and the second PR accepts them again. The commits don't divide this way either.

## As implemented

Uploads, pasted tables and datasets follow one rule. A header row must have the sheet's own columns. A table that starts with a link has no header row, keeps all its rows, and the form says how it was read. Both import forms read more text files than before.

**Recommended.**

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every case of the issue, also for existing collections and for API clients</li><li>One parser in place of two sets of rules</li><li>Short rows, and the template saved with commas, work</li><li>The shared code has tests for both forms</li></ul> | <ul><li>One exception to "all sources alike": commas without a header row</li><li>Finding the separator is now about 40 lines of rules</li></ul> |

## Expand: a warning about commas without a header row

A table with commas and no header row is read as an upload, but not when it is pasted or a dataset. The form could say: "These links contain commas. If the commas separate columns, add the header row."

**A follow-up.** Only the help text should change here.

| Pros | Cons |
| --- | --- |
| <ul><li>The user learns what to do before the import</li><li>Changes nothing about how tables are read</li><li>Perhaps 15 lines and two tests</li></ul> | <ul><li>Also appears for lists of links that are fine, such as UniProt's</li><li>As before this branch, and the mistake can be seen: the **URI** column shows whole lines</li><li>Wrong values don't get in quietly, as such a link normally can't be downloaded</li><li>Touches the form again, and costs a round</li></ul> |

<details><summary>What happens with such a table now</summary>

The sheet has the columns `Condition` and `Replicate`.

| First row of the pasted table | Link | Identifier | Condition | Note in the sheet |
| --- | --- | --- | --- | --- |
| `https://example.org/a.fq,wt_1,wt,1` | The whole line | Made by the form | Default | None |
| `https://example.org/a.fq, wt_1, wt, 1` | `https://example.org/a.fq,` | `wt_1,` | `wt,` | No header row, check the columns |
| `https://example.org/a.fq,patient 1,wild type,1` | `https://example.org/a.fq,patient` | `1,wild` | `type,1` | No header row, check the columns |

- **The last two rows are new to our notes.** They say that such a paste stays a list of links. That only holds without spaces. The form has always cut text without tabs at spaces. With enough cells, the table now goes to the parser.
- **I wouldn't change that here.** The link and the identifier were cut like this before. The sheet now has a note, which it didn't have. Treating these tables as lists of links would take the note away again.
- **Pairs** go to the automatic pairing, as before.
- **The import:** until `fetch_import_failures_26_2` lands, the form can say that the sheet was created though its downloads failed. That branch reports them, which also covers this mistake.
- **A risk that stays:** a server could ignore what follows the comma, for example after `?id=12`. Then the file arrives, and the values are missing. I think this is rare.

The follow-up should cover all three rows, and both pasted tables and datasets. It can also improve the next point.

</details>

## Expand: read these tables too

The form could guess that commas separate columns, for example if every row has as many cells as the sheet has columns.

**No.** The branch had this, and the [second review](subagents/rescope_review.md) showed that it cut UniProt's links.

| Pros | Cons |
| --- | --- |
| <ul><li>Really the same for all sources</li></ul> | <ul><li>Breaks lists of links that work today</li><li>Lists of links are the main use of the paste box. For uploads they aren't</li></ul> |

## Expand: uploads with commas, short rows and no header row

The Codex review asks for these. They are refused with "Could not determine delimiter", as before this branch. The same goes for a row that is longer than the header.

**Not here.** The refusal is right. A better message, which says to add a header row or to use tabs, fits the follow-up about commas.

| Pros | Cons |
| --- | --- |
| <ul><li>The message doesn't say what to do</li></ul> | <ul><li>Nothing is lost</li><li>Accepting them risks cutting links and names</li><li>The message is shared with the rule-based import</li></ul> |

## Expand: the note for links with identifiers only

The Codex review also misses the note about the header row if pasted links have identifiers but no values. An upload of the same table has it.

**No.**

| Pros | Cons |
| --- | --- |
| <ul><li>The same note for all sources</li></ul> | <ul><li>There are no values that could be in the wrong column</li><li>A common way to use the form would get a note that doesn't help</li></ul> |

## Expand: accept a header row that lacks the last columns

Such a table is refused, even if only an optional column is missing. It was imported before. Without its header row it is still accepted.

**Not to be changed here,** as the rule is decided. But it is the most likely question of a Galaxy reviewer, so the PR description should name it.

| Pros | Cons |
| --- | --- |
| <ul><li>A template from before a column was added to the workflow would still work</li><li>No value can land in the wrong column</li></ul> | <ul><li>Pasted tables already have the strict rule in 26.2</li><li>The message says which columns are expected</li><li>Can be relaxed later without refusing anything that works</li></ul> |

## Expand: put columns in order by their names

If all names are there, Galaxy could sort the columns instead of refusing the table.

**Not now,** as in the first evaluation.

| Pros | Cons |
| --- | --- |
| <ul><li>Friendlier, and just as safe for the sheet's own columns</li></ul> | <ul><li>Links and identifiers can have any title, so their order would still matter</li><li>Changes the rule that is decided, and can be added later</li></ul> |

## Expand: all columns after an empty title in Excel

An empty column after the sheet's own columns hides what follows it. Text files don't have this limit.

**Its own issue,** after `workbook_header_words_26_2`.

| Pros | Cons |
| --- | --- |
| <ul><li>Excel and text would agree everywhere</li></ul> | <ul><li>People also use an empty column to set notes apart</li><li>Needs a decision: read these columns, or only name them?</li></ul> |

## Contract: without the rescope

The [alt branch](alts/original_scope.md) has the state before the three additions.

**No.**

| Pros | Cons |
| --- | --- |
| <ul><li>About 40 lines less in the parser, and simpler rules for the separator</li></ul> | <ul><li>Uploads with short rows are refused, though the same table can be pasted</li><li>So is Galaxy's own template saved with commas</li><li>Excel files without a title for the identifiers lose their extra columns, without a message</li></ul> |

## Contract: uploads only

Leave out piece D. This is PR 1 of option 1, without the second.

**No.**

| Pros | Cons |
| --- | --- |
| <ul><li>Half the code</li><li>Fixes the swapped values</li><li>No exception for commas to explain</li></ul> | <ul><li>Pasted tables and datasets still lose all their values without a message, which is half of the issue</li><li>Each source keeps its own rules, which caused the issue</li></ul> |

## Smaller points from the reviews

| Point | Why not here |
| --- | --- |
| A header separated by spaces, with a comma in a title, is refused | It gives a message, and tabs or Galaxy's own header work |
| An empty identifier title is refused if the sheet has no columns of its own | It gives a message. In a text file it looks like a list without identifiers |
| A tab inside the quoted first title of a file with commas | It gives a message, and is very rare |
| An unused cell with the same text as Galaxy's instructions isn't mentioned | The alternative is a false warning for every template |
| A line of only spaces inside a quoted cell loses its spaces | Only in pasted tables and datasets, and very rare |
| The size limit counts characters for pasted tables, and bytes for uploads | It only has to stop files that aren't sample sheets |
| Changed columns with the same text don't read the table again | The form can't change the columns while it is open |
| An upload with only a header row is accepted without rows, a pasted one is refused | As before, and nothing is lost |

## Neighbouring branches

Nothing in this evaluation makes the merges harder.

| Branch | Conflicts with this branch |
| --- | --- |
| `workbook_header_words_26_2` | `SampleSheetGrid.vue`. It should be in the same release, as it names the columns that Galaxy doesn't know |
| `fetch_import_failures_26_2` | `SampleSheetWizard.vue` |
| `sample_sheet_unique_identifiers_25_1` | The same six files as with the base of this branch |
| `import_checksum_columns_25_1` | The same twelve files as with the base. Its changes to `workbook_util.py` are next to those here |
