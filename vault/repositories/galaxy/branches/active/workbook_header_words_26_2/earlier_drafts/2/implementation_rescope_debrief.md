# Rescope debrief

The [first scope evaluation](../1/scope_evaluation.md) recommended expanding with two small items, and both were added. The original scope is kept as an [alt branch](../../alts/original_scope.md).

1. **Both import forms name the columns that Galaxy ignores.** The parsers add an `IgnoredColumn` entry to `parse_log` for each. `IgnoredColumnsAlert.vue` shows them above the rule builder and above the sample sheet's grid. The alert can be dismissed, and comes back if another sheet with other ignored columns is uploaded. Columns without a header aren't listed. The help sheets of the templates say that other columns are ignored.
2. **No error 500 for pairs that have no names.** `Name, URI, Download URL` is refused with the two headers and what to do about it. The same goes for a `Paired Identifier` without a list identifier. Three list identifiers, or two with optional pairs, are refused with the types that Galaxy supports.

Different from the evaluation:

- **The pair's headers** come from the log entry of the split, not from that of the collection type. By then the two links have been merged, and the second entry only names a `Paired Identifier` column that isn't in the sheet.
- **`IgnoredColumn` has no `message`,** like `InferredColumnMapping` next to it. The text is in the client.

## Changed after the review

The [review](../../subagents/rescope_review.md) found no sheet that is read differently than before, but messages that could mislead.

- **The wrong link:** for `Report URL, FASTQ URL, Name` the error said to remove `FASTQ URL`. It now says to keep the one that links to the data.
- **Sheets for an existing collection:** an extra `Genome` column was shown in the grid and had no effect. It is now ignored, and named in the alert like the others.
- **Where to find the names:** the alert pointed to the second sheet of the template, which some templates don't have and which lacks `URI` and `List Identifier`. It now points to the template as a whole.
- **Too many list identifiers:** the error now says how many a workbook can have.

It also found older bugs near this code, which the branch leaves alone:

- **Checksums of pairs in sample sheets:** both files get the checksum of the first. `import_checksum_columns_25_1` fixes this, and also a second `Tag` column that is dropped.
- **`Group Tag` and `Name Tag` in sample sheets** are shown in the grid but don't reach the datasets.
- **A second sheet uploaded in the last step of the rule-based import** keeps the column meanings of the first.
- **Comma-separated exports of sample sheet templates** are refused, because the delimiter isn't recognized.

## Checks

| Check | Result |
| --- | --- |
| Python tests of both parsers | 161 pass |
| Client tests in `Collections` | 131 pass |
| The workbook mapping tests and the two other browser tests | 9 pass with Playwright, 9 with Selenium |
| `vue-tsc` | no errors, after rebuilding the API client package |

## API

The change adds to the API schema, so `schema.ts` changes on a release branch. Nothing existing changes in it.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/workbook_header_words_26_2/differential-review/snapshots/20270102T010923Z-implementation-f75bb56b6ef7.json
  implementation @ f75bb56b6ef7 vs origin/release_26.2 (merge-base 6452a70cad88)
  since 20270102T002022Z-implementation-c718efc047a4:
    commits: 0 same, 0 rebased, 2 changed, 3 new, 2 dropped
    hunks:   12 carried, 17 changed, 37 new, 5 dropped
    new     3e411ded34b6 Baseline tests for the workbook headers Galaxy reads
    changed aacf36f59317 Match the headers of import sheets by whole words (16 differing hunks)
    changed 8439c655e1d1 Keep the links and identifiers of a sample sheet with extra columns (2 differing hunks)
    new     9a7ecd5bd2b2 Say which columns of an import sheet Galaxy ignores
    new     f75bb56b6ef7 Explain why Galaxy cannot import a sheet of unnamed pairs
```
