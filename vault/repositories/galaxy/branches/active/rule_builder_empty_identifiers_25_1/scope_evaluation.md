Run via Claude Opus 5.6.

# Scope evaluation, third round

**Recommendation: expand by one small repair, then stop.** An empty cell in an optional column (Type, Genome, Name, Info or a tag) should be left out of the request. This has to change before the merge, because **the branch made short pasted rows worse.** If such a row lacks its last cell, and that is the Type, Galaxy used to detect the type. Now the form sends an empty one, and the dataset is stored green without a type. It's about 20 lines in `_datasetFor`, plus tests, and it fixes the same old bug for workbooks. A one-line correction for "Split Column(s)" should go along. Everything else should stay as it is.

Reviewed: `a8120bf2f91..9b8757e0440`. The [first](earlier_drafts/1/scope_evaluation.md) and [second round](earlier_drafts/2/scope_evaluation.md) settled the other options, and both expansions are done. The second round missed this fault, which was there already.

**Has it grown too far?** Not yet. The issue is one symptom of "the form imports rows it shouldn't", and the other parts support that. But it's now eight commits for one issue, so nothing else should be added after this.

## Possible Decompositions

The branch adds 665 lines and removes 107. About 180 of the added lines are client code, the rest tests and their helpers. In landing order:

| | Commit | Lines (+/-) | Needs |
| --- | --- | --- | --- |
| 1 | `c25856bec0b` Baseline tests for the button | 102 / 0 | – |
| 2 | `ed9c468148c` Refactoring: the link columns in one place | 7 / 25 | – |
| 3 | `4cc63198180` A failed rule disables the button, errors aren't saved | 105 / 52 | 1 |
| 3b | *If expanded:* empty optional cells are left out | about 20 / 8, plus tests | – |
| 4 | `d704baa30c0` Short pasted rows are filled up | 48 / 5 | 3b |
| 5 | `87d472a0f66` Rules that can't be applied are failed rules | 101 / 16 | 3, 4 |
| 6 | `161cd2b3426` Mapped columns that don't exist are reported before the click | 10 / 18 | 3, 5 |
| 7 | `5ca7f2ab24f` Rows without an identifier are refused | 244 / 6 | 2 to 6 |
| 8 | `9b8757e0440` Rows without a collection name or link are refused | 65 / 2 | 7 |

- **One PR,** reviewed by commit.
- **Two PRs:** 1 to 6 (the form's existing checks work and show early, short rows are read right), then 7 and 8 (empty cells are refused). The first also changes Apply Rules and the tool form, the second doesn't.
- **Three PRs:** 3b and 4 (how rows are read), then 1 to 3, 5 and 6 (rules and early checks), then 7 and 8.

## As implemented

Rows that lack an identifier, a collection name or a link are named, and the button is disabled. Failed rules, rules that can't be applied and mapped columns that don't exist are reported before the click. Short pasted rows are filled up with empty cells.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, and the same bug in the other columns an import needs</li><li>What the second round found is fixed: no frozen form, no endless waiting screen</li><li>Client only. The parser still accepts rows without an identifier, and the API is unchanged</li></ul> | <ul><li>**New fault:** a short row without its Type gives a dataset without a type, and nothing says so. Genome, Name and Info are sent empty too</li><li>**New fault, rare:** the tool form can refuse valid rules after an uneven "Split Column(s)"</li></ul> |

Without the first fault I'd keep it.

## Expand: an empty optional cell means "not given" (recommended)

`_datasetFor` leaves out Type, Genome, Name, Info and tags if their cell is empty, so that Galaxy uses its defaults. "Split Column(s)" keeps the columns of the longer half when there are no rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes both new faults</li><li>Also fixes workbooks and tables where one Type cell is empty. Those give a dataset without a type on the base too</li><li>Completes the rule of the branch: needed cells must be filled, optional ones may be empty</li><li>`_datasetFor` is the same text in 25.1 to `dev` and in `fetch_import_failures_26_2`, so no new conflict there</li></ul> | <ul><li>One more commit in a branch with eight</li><li>One more sentence in the PR, and another short round of review and tests</li></ul> |

**Leave the checksum columns alone.** An empty checksum already fails with a message. Leaving it out would quietly skip a check, which is a decision of its own.

<details><summary>What was run, and what was only read</summary>

**The form (ran):** its real code and template from the base, HEAD and with the change, in Vue 2.7 with jsdom, with stand-ins for the grid and the rule editors. Two rows, the second without its last cell. What the form sends for the second row:

| Last column | Base | HEAD | With the change |
| --- | --- | --- | --- |
| Type | nothing | `"ext": ""` | nothing |
| Genome | nothing | `"dbkey": ""` | nothing |
| Name (separate datasets) | nothing | `"name": ""` | nothing |
| Info | nothing | `"info": ""` | nothing |
| Tag | `null`, which the request model refuses | `""` | nothing |
| Group tag | `group:undefined` | `group:` | nothing |
| Checksum | no value, which the request model refuses | `""`, the dataset fails | as HEAD |

If the cell is there but empty, as in a workbook, the base already sends the values of the HEAD column. The button is enabled in all these cases.

**What Galaxy makes of it (ran):** the worktree's `data_fetch.py` on a small tab-separated file, and separately the code that stores the results.

| Sent | Fetched | Stored |
| --- | --- | --- |
| no Type | `bed`, detected | `bed` |
| empty Type | `ok`, type `""` | `ok`, type `""`, treated as plain data |
| no Name | named after the link | – |
| empty Name | `""` | "Unnamed dataset" |
| empty Genome | `""` | `?`, so no harm |

**How people get there:** a pasted table without tabs is split at spaces, so a row without its last value is short (read). The form then warns that rows "contain differing numbers of columns", on the base as well, but it lets them through.

**Workbook (ran):** the parser gives `None` for an empty File Type cell. The client turns it into `""` (read).

**Where it comes from:** `normalizeRows`, now in `d704baa30c0`. Filling up the rows is right, because rules need it. What's missing is the other end.

**Uneven split (ran):** split column A from columns B and C, keep only the second halves with a filter, then use their second column. The server and the base accept this, and so does HEAD with rows. Without rows, as in the tool form, HEAD says "This rule uses a column that doesn't exist.", so the tool can't be run from the form. The [review after the second rescope](subagents/rescope_review_2.md) suggested keeping the longer half, and that works. I know of no real rules like this. But a preview should miss an error, not invent one.

**The change (ran):** `/var/tmp/empty_list_identifier/scope3/optional_cells.diff`, a sketch. The shared rules specification still gives the same data. The width check in `RuleDefinitions.test.ts` must compare with the longest row instead of the first, or its case of uneven halves fails.

**Only read:** that datasets made before the job starts get the same empty values.

**Not run:** Jest, a browser, a whole import on a server.

**Tests to add:** in the form's test, a short row without its Type, and an empty Type cell. In the tests of the rules, the split followed by a filter.

</details>

**A smaller version** covers only Type, Genome, Name and Info: four lines. It removes the harm, and leaves odd tags such as `group:`. That would do too.

## Contract: don't fill up short rows

Leave out commit 4, which would also remove the first new fault.

| Pros | Cons |
| --- | --- |
| <ul><li>One commit less</li></ul> | <ul><li>A rule's new column would again land in the identifier column of a short row, so a wrong identifier gets past the check</li><li>The filter on emptiness would fail on short rows, although the message tells people to filter</li><li>Workbooks with an empty Type stay broken</li></ul> |

Not recommended.

## Contract: drop an earlier expansion

Leave out commit 8, or commit 5. Versions without them are kept as [original scope](alts/original_scope.md) and [first expansion](alts/expansion_1.md).

| Pros | Cons |
| --- | --- |
| <ul><li>A smaller PR, closer to the issue</li></ul> | <ul><li>Without 8, merged Collection Name cells mix samples silently again</li><li>Without 5, the waiting screen that the second round found is back, unless 6 goes too</li></ul> |

Not recommended, for the reasons given in the earlier rounds. Commit 8 is still the easiest part to take out if a reviewer objects.

## Follow-ups

- **An empty checksum cell:** refuse it before the click, or treat it as not given.
- **Empty values in the API:** the server could treat an empty type as `auto`. That changes the API, so it fits `dev`.
- **Unchanged from the earlier rounds:** a lone forward file in optional pairs, sample sheets that lose a sample, `hash_sha515`, "URL" for remote files, filling in merged cells, repeated identifiers before the click.

**When merging forward (ran, `git merge-tree`):** `RuleDefinitions.test.ts` now conflicts with 26.2 and `dev`, where it was moved. 26.0 has its known conflict in `Form/utilities.js` and `dev` the one in `RuleCollectionBuilder.vue`. 26.1 has none. This is no reason to change the scope.
