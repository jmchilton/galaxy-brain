Run via Claude Opus 5.6.

# Scope evaluation

**Recommendation: expand a little.** Use the new check for the two other kinds of cells an import can't do without: the **Collection Name** column and the **link** column. An empty collection name is the same silent bug as in the issue, from the same merged cells: the samples of several collections end up together in one without a name. An empty link isn't silent, but the import is refused after the click with a message that names no row. It's about 10 more lines in `RuleCollectionBuilder.vue`, plus tests. The parser and the API stay as they are.

Reviewed: `a8120bf2f91..c219d927220`.

## Possible Decompositions

The branch adds 389 lines and removes 93. About 115 of the added lines are code, the rest tests. In landing order, as the commits were split at the time of writing:

| | Piece | Lines (+/-) | Needs |
| --- | --- | --- | --- |
| 1 | Baseline tests for the button | 84 / 0 | – |
| 2 | Refactoring: the link columns in one place | 7 / 25 | – |
| 3 | Fix: a failed rule disables the button, and errors are no longer saved with the rules | 98 / 52 | 1 |
| 4 | Mapped columns that don't exist are reported before the click | 10 / 18 | 3 |
| 5 | Rows without an identifier are refused | 202 / 10 | 2, 3, 4 |
| 6 | *If expanded:* the same for collection names and links | about 15 / 6, plus tests | 5 |

- **One PR,** reviewed by commit.
- **Two PRs:** 1 to 4 (the form's existing checks work and show early), then 5 and 6 (empty cells). The first also changes Apply Rules and the tool form, the second doesn't.

## As implemented

Rows whose list or paired identifier is empty after the rules are named, and the button is disabled. Two older faults that the check ran into are fixed too: failed rules, and mapped columns that don't exist.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes what the issue describes, for workbooks, pasted tables and rules</li><li>Client only, and the API is unchanged</li><li>Already reviewed three times</li></ul> | <ul><li>A merged **Collection Name** cell still goes wrong without a message</li><li>People who fix the identifiers can still be stopped after the click by an empty link</li></ul> |

## Expand: collection names and links too (recommended)

Check every column the import needs, with the same message: "Column A has no collection name in row 2 (https://example.org/s2.txt), row 4 (…)".

- **Collection name:** if the column is mapped and a collection is made.
- **Link** (URL, deferred URL or FTP path): if it is mapped, also when importing separate datasets. Name these rows by their identifier, as the link is what's missing.
- **Not for Apply Rules,** as now.

| Pros | Cons |
| --- | --- |
| <ul><li>The same bug for the same reason: `Collection Name` is a column in Galaxy's own workbook templates</li><li>One rule for reviewers: cells that the import needs must be filled</li><li>An empty link never worked, so nothing that worked is refused</li><li>Helps with Galaxy's own template for paired or unpaired lists, see below</li><li>No new merge conflicts</li></ul> | <ul><li>Collections without a name can no longer be made this way. Nobody is likely to want them</li><li>A row that lacks everything is named in up to three messages</li><li>The issue and the PR title need one more sentence</li></ul> |

<details><summary>What happens now, and how it was checked</summary>

**Ran,** on an exported copy of `c219d927220`:

| Rows | Now |
| --- | --- |
| Workbook with `Collection Name` merged over two rows each: treated (s1, s2), control (s3, s4) | The parser gives `None` for s2 and s4. The form has no message and sends three collections: treated (s1), control (s3) and `""` (s2, s4). The request model accepts the empty name, and the code that stores the results makes an `ok` collection named `""` |
| Pasted row with an identifier and an empty link, deferred or not | No message. The form sends the link `http://`, which the server's URL check refuses: "Could not verify url 'http://'." |
| Workbook with `URI 2 (Optional/Reverse)` left empty for one sample | The parser makes a second row for that sample, with no link |

So by these parts, one sample without a reverse file stops the whole import, although the template calls that column optional. The message would name the row, and it could be filtered out. I didn't try what Galaxy then makes of a pair with only a forward file.

**Read only:** that the URL check also runs for deferred links. That an empty FTP path is refused. That after an error the form has no **Okay** button in the import wizard on 25.1, so the rules can't be corrected there.

**Tried:** the change in that copy (15 lines added, 6 removed). The branch's 11 tests still passed and the messages appeared. It named rows with no link only by position. Trial merges of this one file with 26.0 to 26.2, `dev` and `fetch_import_failures_26_2` have the same conflicts as without it: one with `dev`. The diff is `/var/tmp/empty_list_identifier/scope/expansion.diff`, as a sketch.

**Not run:** a whole import on a server or in a browser. Building a collection from datasets in the history with an empty collection name.

**No overlap with `fetch_import_failures_26_2`:** it reports links missing from sample sheets, and downloads that fail. In the rule builder it has no check before the import.

</details>

## Expand: repeated identifiers and wrong pair indicators before the click

Both are refused already, but only after the click and without naming the row.

| Pros | Cons |
| --- | --- |
| <ul><li>All checks of the form would be in one place</li><li>In the import wizard on 25.1 the error page is a dead end</li></ul> | <ul><li>Nothing wrong is imported today</li><li>Needs the grouping logic of `buildRequestElements` a second time, or a rewrite of it</li><li>`fetch_import_failures_26_2` adds a way back from the error page</li></ul> |

Not recommended here. A reasonable follow-up.

## Expand: identifiers in sample sheets

The evaluation of `fetch_import_failures_26_2` suggested fixing this next to this branch. Two links that end in the same file name get the same automatic identifier, and one sample is lost without a message.

| Pros | Cons |
| --- | --- |
| <ul><li>Samples are lost silently, and 25.1 has it too</li></ul> | <ul><li>Another form, with no code in common</li><li>Mostly about how names are made, not about empty cells</li><li>`fetch_import_failures_26_2` changes the same grid</li></ul> |

Not recommended here, but it should get **its own issue and branch from 25.1**. Nothing tracks it yet.

<details><summary>What was checked</summary>

**Ran:** `withAutoListIdentifiers` names `s1/quant.sf` and `s2/quant.sf` both `quant`. Storing two elements with that name gives an `ok` collection with one element, and two datasets. **Read only:** the sheet's check for repeated values looks at `element_identifier`, but the column is called `list_identifiers`, so it never finds one.

</details>

## Expand: fill in merged cells

| Pros | Cons |
| --- | --- |
| <ul><li>It's what people mean by a merged cell</li></ul> | <ul><li>A new feature in the parser</li><li>Doesn't help with pasted tables, or a group named only in its first row</li></ul> |

Not recommended here. With the check in place it can come later, on `dev`.

## Expand: refuse empty names on the server

Either in `POST /api/tools/fetch`, or where `DatasetCollectionElement` turns an empty name into `None`.

| Pros | Cons |
| --- | --- |
| <ul><li>Protects API clients too</li></ul> | <ul><li>Changes what the API accepts, in a release</li><li>The second would also hit tools and workflows that make such collections today</li><li>The form needs its own message anyway</li></ul> |

Not recommended here. It fits `dev`.

## Expand: the leftovers of the reviews

- **A rule that throws instead of returning an error** leaves the form as it was (Codex 5). It's about rules in general, so a follow-up.
- **An emptiness filter that also finds spaces made by a rule** (Codex 4). No: it must work like the one on the server.
- **A warning that can't be dismissed** (implementation review). No: it concerns all messages and is older than the branch.

## Contract: only the identifier check

Leave out pieces 2 to 4: the link columns in one place, the errors kept out of the rules, and the early message for missing columns.

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer files, and Apply Rules and the tool form stay untouched</li><li>No conflict in `Form/utilities.js` with 26.0</li></ul> | <ul><li>A failed rule would leave the button enabled again</li><li>The new check would need special cases for failed rules and missing columns, which the thermo-nuclear review had removed</li></ul> |

Not recommended.
