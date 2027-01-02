# Scope evaluation

Run via Claude Opus 5.6 at low effort.

**Recommendation: expand, modestly.** Tell users which columns of their sheet aren't used, and replace the error 500 for two links without a list identifier with a message that says what to change. Everything else stays as it is.

- **Why the message belongs here:** columns that Galaxy read until now, such as `Tags (comma separated)`, `Genome (hg38)` and `File name`, are now ignored, and nothing says so. On a release branch that needs an answer. The code already has a comment where the note is missing: "make a note in parse log that this column was skipped".
- **Why the error belongs here:** the issue names this error for single datasets. The branch fixes it for `Urine`, but not for a second real link such as `Download URL`.

This is the first evaluation, of `80fd5e35f3b`. What I say about the parsers comes from running them on that commit, and what I say about the forms from reading.

## Possible decompositions

The branch has about 170 added lines of code and 320 of tests. It could split like this:

| Order | PR | Contains |
| --- | --- | --- |
| 1 | Sample sheets keep their links and identifiers | The third commit. It applies to `release_26.2` without the other two |
| 2 | Headers are matched by whole words | The first two commits: baseline cases, the rule in both languages, the names in `rule_targets.yml` |
| 3 | Say which columns aren't used | The expansion below. It needs 1, because ignored links belong in the message too |
| any | No error 500 for two links without a list identifier | The other half of the expansion, in `workbooks.py` only |

## Recommended: say what isn't used, and no error 500

Both import forms show one line with the headers that Galaxy doesn't use. A sheet that describes pairs without a list identifier is refused with a reason.

| Pros | Cons |
| --- | --- |
| <ul><li>Nobody loses metadata without a word, also for headers that were never read, such as `Paired Indicator` or `Organism`</li><li>Covers the spellings that the reviews found missing, without accepting more of them</li><li>The server has the place for it, and both forms get the server's answer already</li><li>Ends the error 500 that the issue describes</li></ul> | <ul><li>About 60 more lines without tests, and a regenerated API schema, on a release branch</li><li>Lab sheets with many columns of their own get a long line</li><li>Touches `SampleSheetGrid.vue` and `BuildFileSetWizard.vue`, which neighbouring branches change too</li></ul> |

<details><summary>What to implement</summary>

### What the user sees

**1. An info alert, which can be dismissed,** above the rule builder and above the sample sheet's grid:

> Galaxy doesn't use these columns of the sheet: Genotype, Urine, Genome size. The names it reads are in the "Supplying Extra Metadata" sheet of the template.

- No alert if all columns are used. Headers are shown as they are in the sheet, in its order. Blank headers, which trailing commas make in a CSV file, are left out.
- In a sample sheet it also lists known columns that can't be used there, such as `Download URL`. The same sentence fits.
- Info and not a warning: extra columns are normal.

**2. Instead of "An internal server error occurred",** for `Name, URI, Download URL`:

> The sheet describes pairs (URI, Download URL), but has no "List Identifier" column to name them. Add one, or keep only one column of links to import single datasets.

The same `assert` also fails for a `Paired Identifier` without a list identifier, for three list identifiers, and for two of them with an optional pair. The first gets the message above, if it is worded to fit one column too. The others get: "Galaxy can't import a collection of type list:list:list from a sheet."

**3. One sentence in the template's help sheet:** "Columns with other names are ignored."

### Files

- **`rule_target_columns.py`:** a model `IgnoredColumn` beside `InferredColumnMapping`, with `message`, `column_index` and `ignored_column` (the header). `column_titles_to_headers` returns them as a third list, filled where the comment is now.
    - Keep them out of the second list: both parsers use it for the positions of the cells.
- **`workbooks.py` and `sample_sheet_workbook.py`:** add `IgnoredColumn` to both `AnyLogMessage` unions, and the list to `parse_log`.
- **`workbooks.py`:** replace the `assert collection_type in [...]` in `parse` with two `RequestParameterInvalidException`s. A type that starts with ":" has no list identifier. The titles are in `log_entry.from_columns`.
- **`EXTRA_COLUMN_INSTRUCTIONS`** in both parsers: the sentence for the help sheet.
    - **Don't add it to `INSTRUCTIONS_BY_TYPE`.** The parser recognizes the instructions on the first sheet by their exact text. With changed wording, a template that somebody downloaded earlier, with a second `List Identifier` column above the instructions, was refused: "Row 8 has values but nothing in the "URI" column."
- **Client schema:** regenerate with `make update-client-api-schema`.
- **`wizard/IgnoredColumnsAlert.vue`,** new: takes the list of headers, shows the alert or nothing.
- **`wizard/fetchWorkbooks.ts`:** a function `ignoredColumns(parseLog)` that both forms use. `forBuilder` returns its result as `ignoredColumns`, so that it always belongs to the sheet in the rule builder.
- **`BuildFileSetWizard.vue`:** the alert in the step `rule-builder`, above `RuleCollectionBuilder`.
- **`SampleSheetGrid.vue`:** the alert above the grid, from `initialElements.parse_log`, next to `extraColumns`. In the grid it covers uploaded, pasted and dropped sheets at once, and it stays out of the part of `SampleSheetWizard.vue` that `fetch_import_failures_26_2` rewrites.
- **`navigation.yml`:** one selector for the alert.

### Tests

- **`test_fetch_workbooks.py`:** `workbook_example_5.tsv` lists `Genotype`, `Urine`, `Genome size` as ignored, and a blank header isn't listed. Two links without a list identifier, and three list identifiers, raise `RequestParameterInvalidException`, the first with both titles.
- **`test_sample_sheet_workbook.py`:** extra columns `Download URL` and `Notes` are listed, `Genome` isn't.
- **`fetchWorkbooks.test.ts`:** `forBuilder` returns the ignored headers.
- **`SampleSheetGrid.test.ts`:** the alert names the columns, and isn't there without any.
- **Browser:** no new test. `test_unrelated_columns_of_workbook_are_ignored` and `test_collection_input_sample_sheet_from_workbook_with_extra_columns` also check the alert. Both take a screenshot already.

### Not included

- **Columns to the right of an empty header in an Excel file.** Galaxy stops reading headers there, so it can't list them.
- **Sheets for an existing collection.** An extra `Genome` column is shown in the grid but has no effect, as before.
- **After `sample_sheet_unique_identifiers_25_1` is merged,** sample sheets ignore a `Name` column in the client, so the alert doesn't list it. Whoever merges the two should take `name` out of the accepted types in `_read_extra_column_headers` instead.

</details>

## As implemented

Columns are matched by whole words, and extra columns of a sample sheet can't replace its links and identifiers.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the wrong files, wrong genomes and stopped imports of the issue</li><li>Reviewed twice and tested in both forms</li></ul> | <ul><li>A column that was read before can now be ignored without a word</li><li>`Name, URI, Download URL` still ends in an error 500</li></ul> |

## Show how every column was read

A table of all columns with what Galaxy took each for, including pairs and the collection type.

| Pros | Cons |
| --- | --- |
| <ul><li>Would also point at pairs made from `URI` and `Download URL`</li><li>The server returns all of it already</li></ul> | <ul><li>The rule builder already lists the columns it uses, and the grid shows them as its columns</li><li>New interface to design, for a release branch</li></ul> |

## No pairs from `URI` and `Download URL`

In a rule-based import, a second link column still turns every sample into a pair, also if its cells are empty.

| Pros | Cons |
| --- | --- |
| <ul><li>The last way in which a lab sheet with one extra link goes wrong</li></ul> | <ul><li>Two links are how a sheet describes pairs, and headers such as `FASTQ URL` and `Mate URL` can't be told apart from `URI` and `Download URL`</li><li>Asking for "1" and "2" or "forward" and "reverse" would refuse sheets that work today</li><li>The rule builder shows it: two rows for each sample, and a paired indicator</li></ul> |

If John wants it, the cheapest step is a sentence in the same alert. The server's log already names both columns.

## Read `Paired Indicator`

The rule builder's own label would count as `Paired Identifier`. It was already decided to leave this out, and I agree.

| Pros | Cons |
| --- | --- |
| <ul><li>`URI, List Identifier, Paired Indicator` would become pairs. Today it is a flat list with repeated identifiers</li></ul> | <ul><li>`URI, Name, Paired Indicator` imports datasets today and would be refused</li><li>Beside two links, the indicator appears twice, so the parser must drop the sheet's own</li><li>With the recommended scope, the alert says that the column isn't used</li></ul> |

## Narrow the workflow editor's warning

The editor objects to sample sheet columns such as `Download URL` or `List Identifier`, which sample sheets now handle well.

| Pros | Cons |
| --- | --- |
| <ul><li>The author of a workflow could use more names</li></ul> | <ul><li>The warning is still needed for `url` and `list_identifiers`: a workflow column with such a name replaces the sample's link or identifier</li><li>It would need a second rule for the editor, for names that few people want</li><li>The name is kept in spite of the warning</li></ul> |

## Only document the ignored columns

Only the sentence in the template's help sheet, without the alert. It is part of the recommended scope.

| Pros | Cons |
| --- | --- |
| <ul><li>Two lines</li></ul> | <ul><li>Nobody sees it who uploads a sheet of their own, which is where such columns come from</li></ul> |

## Contract

Either only the sample sheet fix, or only a stricter `uri` and `url`.

| Pros | Cons |
| --- | --- |
| <ul><li>Hardly any sheet that works today would change</li><li>The sample sheet fix applies on its own</li></ul> | <ul><li>`Sample type` and `Genotype`, the most common cases, would still stop the import</li><li>`Genome size` would still become the genome, without a message</li></ul> |
