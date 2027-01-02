# Scope evaluation, third

Run via Claude Opus 5.6 at low effort.

**Recommendation: keep the scope as implemented.** It doesn't need to grow or shrink before the final review.

- **Not smaller:** the commits are about one thing, which is what Galaxy does with the columns of an import sheet. About 300 lines of code were added, and each commit can be read alone.
- **Not larger:** the open bugs near this code are older, and the branch makes only one of them slightly worse. None is worth stopping for.

**One condition for merging:** [`sample_sheet_unique_identifiers_25_1`](../sample_sheet_unique_identifiers_25_1/index.md) should be in the same release, if possible first. In a sample sheet, a name column still replaces the samples' identifiers, and samples with the same name are lost without a message. That branch fixes it. Until then, this branch adds two headers to the problem: `Sample names` and `Dataset names`, which were ignored before. See [below](#ignore-name-columns-of-sample-sheets-here).

This evaluates `bbec37c3ae3`. The [first](earlier_drafts/1/scope_evaluation.md) and [second](earlier_drafts/2/scope_evaluation.md) evaluations each led to an expansion. I ran both parsers on a few sheets and tried the merges with Git. The rest comes from reading.

## Possible decompositions

295 added lines of code, 14 generated, 559 of tests.

| Commit | Contains | Code | Tests |
| --- | --- | --- | --- |
| `3e411ded34b`, `a6b02f2b50c`, `dd9d59560b4` | Headers are matched by whole words | +138 | +259 |
| `bfd392d362a` | Extra columns of a sample sheet can't replace links and identifiers | +28 | +61 |
| `173546f6a53` | The forms name the ignored columns | +86, and the API schema | +51 |
| `b07d2596091` | Pairs without names are refused with a reason | +28 | +33 |
| `8b9b2104dc5` | Group and name tags of a sample sheet arrive | +12 | +47 |
| `bbec37c3ae3` | A second sheet is read by its own headers | +7 | +112 |

### Option A: by topic, four PRs

**The one I suggest if John prefers smaller PRs.**

| Order | PR | Commits |
| --- | --- | --- |
| 1 | Import sheets only read columns that are named like Galaxy's own | `3e411ded34b`, `dd9d59560b4`, `bfd392d362a` |
| 2 | Import forms say what they can't use | `173546f6a53`, `b07d2596091` |
| any | Group and name tags of sample sheets | `8b9b2104dc5` |
| any | A second sheet is read by its own headers | `bbec37c3ae3` |

- **1 is the whole issue.** 2 needs it, and both should be in the same release. With 1 alone, `Genome (hg38)` or `Patient name` is ignored without a word.
- **The last two** are small client fixes. Their code applies to `release_26.2` as it is. Their browser tests extend tests of 1 and 2, so they need small changes to go first.

### Option B: undisputed fixes first, two PRs

| Order | PR | Commits |
| --- | --- | --- |
| 1 | Fixes that don't change which headers are read | `bfd392d362a`, `b07d2596091`, `8b9b2104dc5`, `bbec37c3ae3` |
| 2 | Whole words, and the message about ignored columns | `3e411ded34b`, `dd9d59560b4`, `173546f6a53` |

Good if the list of accepted names needs a long discussion, because the wrong downloads are then fixed meanwhile. But the first PR is four unrelated fixes, and the commits must be reordered, with conflicts mostly in the tests.

### Option C: the issue and the rest, two PRs

The first is PR 1 of option A, and the second is everything else. This is the least work, as the commits are in this order already.

## As implemented

Headers are matched by whole words, and extra columns of a sample sheet can't replace its links. The forms name the ignored columns, unnamed pairs are refused with a reason, tags of sample sheets arrive, and a second sheet is read by its own headers.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, except for name columns in sample sheets</li><li>The new message is true for most sheets, and following its advice works</li><li>26.2 is still a release candidate, so this is a good time to change which headers count</li><li>No new kinds of conflicts: three of the four neighbouring branches conflict with `release_26.2` in the same files without this branch</li></ul> | <ul><li>A reviewer has to follow a rule about names, a new message and three bug fixes</li><li>Changes the API schema on a release branch, by adding to it</li><li>Name columns depend on another branch</li></ul> |

<details><summary>For whoever merges the neighbouring branches</summary>

- **`sample_sheet_unique_identifiers_25_1`** drops `name` columns in the client, after the server has accepted them. The message then doesn't list them, although they aren't used. Take `name` out of the allowed types in `_read_extra_column_headers`, and out of the help sheet for sample sheets.
- **`import_checksum_columns_25_1`** gives each tag column its own field. Use its `ownText` with this branch's `TAG_PREFIXES` and split at commas and semicolons. Taking either side alone loses something.
- **`fetch_import_failures_26_2`** conflicts only in `BuildFileSetWizard.test.ts`, where both add tests.
- **`rule_builder_metadata_url_25_1`** conflicts in `rule_target_models.py`, as it does without this branch.

</details>

## Contract: move the second expansion to PRs of its own

Without `8b9b2104dc5` and `bbec37c3ae3`, as in the [alt branch](alts/expansion_1.md).

| Pros | Cons |
| --- | --- |
| <ul><li>Neither fix is about how headers are matched</li><li>A shorter PR description</li></ul> | <ul><li>Saves only 19 lines of code</li><li>The message would again suggest that `Group Tag` is used when it isn't</li><li>A user who corrects a header and uploads the sheet again could get the genome as the link</li><li>Two more PRs to review, in files that four branches change</li></ul> |

## Contract to the issue

Only the first three commits, as in the [alt branch](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>One topic, and no change of the API schema</li></ul> | <ul><li>Headers that are read today, such as `Genome (hg38)` or `Hash MD5 Sum for read 1`, would be ignored without a word. For a checksum, that means a check is skipped and nobody knows</li><li>`Name, URI, Download URL` ends in an error 500 again, which the issue describes for `Urine`</li></ul> |

## Ignore name columns of sample sheets here

Take `name` out of the types that an extra column can have, so that `Name` and `Sample names` are ignored and listed in the message. **If John wants one more expansion, this is the one.**

| Pros | Cons |
| --- | --- |
| <ul><li>Ends the last way in which an extra column replaces an identifier, and no longer depends on another branch</li><li>About three lines, and the message is right without more work</li><li>The merge notes ask for the same change anyway</li></ul> | <ul><li>It was decided to leave this to `sample_sheet_unique_identifiers_25_1`, which has it, with tests, for 25.1 too</li><li>`Name` must leave the help sheet of sample sheets, but not that of the rule-based import. They share the list</li></ul> |

**What goes wrong without it:** nothing, if the other branch is in the same release. Otherwise, a sheet with `Sample names` that imports well today can lose samples. Such a column is rare. `Name` and `Sample name` do the same today, with or without this branch.

## A sheet stays after choosing another source

Somebody uploads a sheet in the rule-based import, goes back, and pastes a table instead. The last step still shows the sheet. `ruleBuilderModalEntryProps` in `BuildFileSetWizard.vue` prefers the sheet without looking at the chosen source.

| Pros | Cons |
| --- | --- |
| <ul><li>One condition, in a file that the branch changes</li></ul> | <ul><li>Nothing to do with headers, and the branch doesn't make it worse</li><li>The user sees the wrong table before importing</li><li>Not yet tried in a browser</li></ul> |

**A small PR of its own.**

## Repeated columns

With `Genome` and `Build` in one sheet, only the first counts. The message doesn't name the second. The same goes for a second `Tag` column in a sample sheet.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes the last gap of the message</li></ul> | <ul><li>`import_checksum_columns_25_1` fixes it for tags</li><li>Which types can repeat differs between the two forms, so it needs a rule for each</li><li>Rare, and was so before</li></ul> |

**Leave it,** and mention it in the PR.

## Columns to the right of an empty header in Excel

Galaxy stops at the first empty header of an Excel file. The columns after it are neither read nor named in the message. In a CSV file they are read.

| Pros | Cons |
| --- | --- |
| <ul><li>Also loses metadata without a word</li></ul> | <ul><li>Needs a decision first: read them, or only name them?</li><li>Reading them could take a legend beside the table for data, in sheets that import today</li></ul> |

**Its own issue.**

## Comma-separated exports of sample sheet templates

Galaxy refuses its own template when it is saved as CSV, because it can't tell the delimiter.

| Pros | Cons |
| --- | --- |
| <ul><li>Affects everybody who saves the template as CSV</li></ul> | <ul><li>Not about headers, and the user gets a message</li><li>`import_checksum_columns_25_1` changes the same function</li></ul> |

**Its own issue,** after that branch is merged.

## Smaller points from the reviews

| Point | Why not here |
| --- | --- |
| `FASTQ URL R1` isn't read | It wasn't before. Reading terms in the middle brings back `Sample URL status` as a link |
| `Hash MD5 Sum for read 1` is no longer read | Rare, and the message names it |
| `a, b` in a `Group Tag` column of the rule-based import gives `group:a` and a plain `b`. Sample sheets now give both the prefix | The difference is small. It belongs to the rule builder, which also works without sheets |
| `URI` and `Download URL` still make pairs in a collection | Two links are how a sheet describes pairs, and the rule builder shows it |
| A deferred link next to an ordinary one gives both files the setting of the first | It was so before, and is about pairs |
