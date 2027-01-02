# Scope evaluation, second

Run via Claude Opus 5.6 at low effort.

**Recommendation: expand by two small client fixes, then stop.** Both are needed for the branch's new alert to be right:

1. **`Group Tag` and `Name Tag` columns of a sample sheet reach the datasets.** The alert names the columns that Galaxy doesn't use. These two aren't named and are shown in the grid, but are then dropped without a word.
2. **A second sheet uploaded in the last step of the rule-based import gets its own column mapping.** Somebody who reads the alert, corrects a header and uploads the sheet again is in exactly this step. Galaxy then reads the new sheet with the columns of the old one.

Together this is about 20 lines in two Vue files, without a change to the API or the parsers. The other scopes are separate issues or not worth it.

This evaluates `92d1936b1ad`. The [first evaluation](../1/scope_evaluation.md) led to the [first expansion](implementation_rescope_debrief.md). What I say about parsers, headers and stored tags comes from running that code. What I say about the forms comes from reading it, so reproduce both bugs before fixing them.

## Possible decompositions

The branch has about 280 added lines of code and 400 of tests, a good half of those in the list of headers. It could split like this:

| Order | PR | Contains |
| --- | --- | --- |
| 1 | Sample sheets keep their links and identifiers | `8439c655e1d` |
| 2 | Headers are matched by whole words | `3e411ded34b`, `aacf36f5931` |
| 3 | The forms say which columns aren't used | `cf0bd8901c3`, and both parts of this expansion. Needs 1. The only one that changes the API schema |
| any | No error 500 for pairs without names | `7d7d5f26c65` |

## Recommended: group and name tags, and a new mapping for a new sheet

| Pros | Cons |
| --- | --- |
| <ul><li>Same problem for the same user: a column of the sheet gets lost or misread without a message</li><li>The help sheet of the template offers `Group Tag` and `Name Tag`, and the parser already sends them</li><li>The branch adds to the first bug: `Name Tag 1` used to be read as a name and is now dropped</li><li>The branch invites the second bug, by asking for other headers in the step where a new sheet is misread</li><li>No API change, and the same tags as in the rule-based import</li></ul> | <ul><li>Touches the function that `import_checksum_columns_25_1` rewrites. That merge has conflicts anyway</li><li>A second upload discards rules and a collection name that the user had entered, also if the columns are the same</li><li>A second `Group Tag` column stays unused until `import_checksum_columns_25_1` is merged</li></ul> |

<details><summary>1. Group and name tags: what to implement</summary>

### What the user sees

A sample sheet with `Group Tag` = `treated` and `Name Tag` = `liver` gives datasets tagged `group:treated` and `name:liver`. In a sheet of pairs, both files get them, as with `Tag`. Nothing changes in the grid.

### `client/src/components/Collections/sheet/SampleSheetGrid.vue`

Replace the `tags` case in `attachExtraMetadata` with one for all three types:

```ts
/** What Galaxy puts before the tags of each type of tag column. */
const TAG_PREFIXES: Partial<Record<ParsedFetchWorkbookColumnType, string>> = {
    tags: "",
    group_tags: "group:",
    name_tag: "name:",
};
```

```ts
const tagPrefix = TAG_PREFIXES[extraColumnType];
// ...
} else if (tagPrefix !== undefined && extraColumnTypeIndex === 0 && extraValue) {
    const tags = extraValue.split(",").map((tag) => tagPrefix + tag.trim());
    urlElement.tags = [...(urlElement.tags ?? []), ...tags];
}
```

- **Append** instead of assigning, or the last of the three columns wins.
- **`extraColumnTypeIndex === 0`**, because `extraValue` is always the cell of the first column of its type. Without the check, `Tag` and `Tag 2` would send the first tag twice.
- **Put the prefix before each part.** The server splits tags at commas too: `group:treated, batch1` is stored as `group:treated` and a plain `batch1`.
- **Blank cells add nothing.** The server would store `group:` as a tag called `group`.

### Beside `import_checksum_columns_25_1`

That branch reads each tag column from its own cell (`ownText`) and gives each grid column its own field. It lists `Group Tag` and `Name Tag` as not done. Don't copy its part: with only the tags changed, the second column would be sent correctly but shown with the values of the first.

When the two meet, its case for `tags` becomes the case for all three, and the check of the index goes:

```ts
} else if (tagPrefix !== undefined && ownText) {
    const tags = ownText.split(",").map((tag) => tagPrefix + tag.trim());
    urlElement.tags = [...(urlElement.tags ?? []), ...tags];
}
```

This also covers repeated `Group Tag` columns. Put it into the merge notes of both records, because resolving the conflict with either side alone loses something.

### Tests

- **`SampleSheetGrid.test.ts`**, next to "applies workbook metadata to the forward or reverse URL its column names": a paired sheet with `tags` = `a, b`, `group_tags` = `treated, batch1` and `name_tag` = `liver`. Both files get `a`, `b`, `group:treated`, `group:batch1`, `name:liver`. A second row with blank cells gets no tags.
- **Browser:** add `Group Tag` and `Name Tag` to the sheet in `test_collection_input_sample_sheet_from_workbook_with_extra_columns`, and check the tags of the imported datasets. The alert must still list only the four others. No new test.

</details>

<details><summary>2. A second sheet: what to implement</summary>

### What goes wrong today

The upload icon in the title works in every step. In the last one, the rows and the alert change, but `RuleCollectionBuilder` takes `initialMapping` only once, when it is created.

| First sheet | Corrected sheet | Result |
| --- | --- | --- |
| `List Identifier, URI, Genom` | `List Identifier, URI, Genome` | The genome isn't set, and the alert is gone |
| `List Identifier, Genom, URI` | `List Identifier, Genome, URI` | `hg38` is taken for the link |

### What the user sees

The rule builder starts again with the columns of the new sheet, without the earlier rules and collection name. Going back a step does the same today.

### `client/src/components/Collections/BuildFileSetWizard.vue`

- A counter, `const workbookUploads = ref(0)`, which goes up in `handleUploadedData`, and `:key="workbookUploads"` on `RuleCollectionBuilder`.
- **In the same function, `ruleState.value = false`.** A new rule builder reports its state only if it is valid. After a sheet of datasets, a sheet for a collection would leave **Import** enabled although the collection has no name yet.
- **Don't make the key from `initialMapping`.** The rule builder edits that array in place, so it would restart while the user changes the mapping.

`fetch_import_failures_26_2` changes this file too, in other lines. It hides the upload icon during an import, which fits.

### Tests

- **`test_workbook_mapping.py`:** one new test. Upload `workbook_example_1.tsv` and then `workbook_example_5.tsv` with the same shortcut, wait for the alert, which only the second sheet has, and check for `list_identifiers`, `url`, `dbkey`. Without the fix, the first is `name`.
- **`BuildFileSetWizard.test.ts`:** a sheet of datasets, then one for a collection. **Import** is enabled after the first and disabled after the second.

</details>

## As implemented

Headers are matched by whole words, sample sheets keep their links and identifiers, the forms name the ignored columns, and unnamed pairs are refused with a reason.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes everything in the issue, and has been reviewed</li><li>Nothing new to test</li></ul> | <ul><li>The alert suggests that `Group Tag` and `Name Tag` are used</li><li>Following the alert's advice can lead to a wrong import</li></ul> |

## Columns to the right of an empty header in Excel

Galaxy stops at the first empty header of an Excel file, so the columns after it are neither read nor named in the alert. In a CSV file they are read.

| Pros | Cons |
| --- | --- |
| <ul><li>Also loses metadata without a message: `URI, Name, (empty), Notes, Genome` loses the genome in Excel and keeps it as CSV</li><li>A few lines in `read_column_header_titles`</li></ul> | <ul><li>An empty column in Excel often separates a second table or a legend. A `Type` or `URL` there would start to count, in sheets that import today</li><li>This branch reads fewer columns by accident, and this would read more</li><li>Needs a decision first: read them, or only report them?</li></ul> |

**Its own issue.** It is independent and easy to describe: the same sheet gives different results as Excel and as CSV. The instructions in the templates aren't in the way, as they start below the header row.

## Comma-separated exports of sample sheet templates

A template of a sample sheet, filled in and saved as CSV, is refused: "not a parsable as a valid CSV or TSV". Exports with tabs and semicolons work.

| Pros | Cons |
| --- | --- |
| <ul><li>Affects every user who saves Galaxy's own template as CSV</li></ul> | <ul><li>Not about headers, and nothing is lost: the user gets a message</li><li>Needs another way to guess the delimiter, as the instructions in the template contain commas. That affects every text sheet</li><li>`import_checksum_columns_25_1` changes the same function, but doesn't fix this</li></ul> |

**Its own issue,** after that branch is merged.

## Terms in the middle of a header

`FASTQ URL R1` isn't read, because words stand on both sides of `URL`. `FASTQ R1 URL` and `URL R1` are read.

| Pros | Cons |
| --- | --- |
| <ul><li>A plausible header for paired files</li></ul> | <ul><li>Wasn't read before either, so nothing gets worse</li><li>The user is told: the sheet is refused, or the column is in the alert</li><li>Reading terms anywhere brings back `Sample URL status` as a link, which is the bug of this issue</li></ul> |

**Leave it.** If users ask for it, `R1` and `R2` could be left out like "forward" and "reverse" are now. That is a smaller step than matching in the middle.

## Contract to the original scope

Only the matching and the protection of links and identifiers, as in the [alt branch](../../alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>No API schema change on a release branch</li><li>The two bugs of the recommended scope would be less visible</li></ul> | <ul><li>Headers that were read until now, such as `Genome (hg38)`, would be ignored without a word</li><li>`Name, URI, Download URL` ends in an error 500 again</li></ul> |

## Also found, not included

**A workbook stays in the rule-based import.** After uploading one, a user who goes back and chooses another source, such as pasted data, still gets the workbook's table in the last step. `ruleBuilderModalEntryProps` prefers the workbook without looking at the chosen source. I found this by reading only. It has nothing to do with headers, so it should be a small issue of its own.
