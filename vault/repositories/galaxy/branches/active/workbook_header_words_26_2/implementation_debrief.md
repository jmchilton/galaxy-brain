# Implementation debrief

Galaxy reads a column of an import sheet only if its header has one of Galaxy's own names as whole words, and says which columns it ignores. In a sample sheet, an extra column such as `Download URL` can't replace a sample's link or identifier anymore.

The branch is ready for the final review. This describes its first eight commits. Polishing added two small ones, see the [polish debrief](polish_debrief.md).

## What changes for users

| Sheet | Before | Now |
| --- | --- | --- |
| Sample sheet with an extra `Download URL` | **Galaxy imports the other link** and says that the collection was created | The sample's own file |
| Sample sheet with an extra `List Identifier` | All samples get its value as their name | Ignored |
| `Genotype`, `Sample type` | Read as the file type, and the import stops | Ignored |
| `Urine`, `Genome size` | Read as a link and as the genome | Ignored |
| Ignored columns | No message | Both forms list them |
| `Name, URI, Download URL` in the rule-based import | "An internal server error occurred" | The error says what to change |
| `Group Tag`, `Name Tag` in a sample sheet | Shown, but missing from the datasets | The datasets have the tags |
| A second sheet in the last step of the rule-based import | Read with the columns of the first | Read by its own headers |

The first two rows, the tags and the second sheet were reproduced in a browser before the fix.

## Choices

- **Whole words, and everyday words only as the whole header.** `rule_targets.yml` lists the names for the server and the client. The rule itself exists in Python and in TypeScript, and one list of headers tests both. All 88 spellings from Galaxy's own texts and tests are still read.
- **Kept as names:** `Sample name`, `Dataset name`, `Genome assembly`. In the rule-based import this gives no wrong result.
- **No longer read,** but named in the message: `File name`, `Tags (comma separated)`, `Genome (hg38)`, and words written together, such as `downloadurl`.
- **Sheets for an existing collection** have no extra columns. An extra `Genome` was shown there but did nothing.
- **A second sheet discards** rules and a collection name that were already entered.

More in the [initial](initial_implementation_debrief.md) and [rescope](implementation_rescope_debrief.md) debriefs.

## Scope

Both allowed expansions were used. The first added the message about ignored columns and the explained errors, the second the group and name tags and the second sheet. The [third evaluation](scope_evaluation.md) recommends to keep the scope. It also suggests how to split the branch, if John prefers smaller PRs.

The versions before each expansion: [original scope](alts/original_scope.md), [first expansion](alts/expansion_1.md).

## Questions for John

1. **Is 26.2 the right base?** The bug is in 25.1 too. See [below](#backport-to-251) for what a backport needs.
2. **Can `sample_sheet_unique_identifiers_25_1` be merged first,** or at least in the same release? Until then a name column in a sample sheet still replaces the identifiers. This branch adds `Sample names` and `Dataset names` to the headers that do this.
3. **Should these three stay names:** `Sample name`, `Dataset name`, `Genome assembly`?
4. **One PR or several?** The API schema gets one new entry on a release branch, for the ignored columns.

## Known gaps

- **Rule-based import:** `Download URL` next to `URI` still makes pairs. The PR text must not promise otherwise.
- **A repeated column,** such as a second `Tag` in a sample sheet, is neither used nor named in the message. `import_checksum_columns_25_1` fixes tags and checksums.
- **`Paired Indicator`,** the rule builder's own label, is ignored. Reading it would break sheets that work today.
- **The workflow editor** still warns about column names such as `Download URL`, which sample sheets now handle.

Possible issues of their own, all older:

- In an Excel file, columns to the right of an empty header aren't read.
- Sample sheet templates that are saved with commas are refused.
- After an upload, going back and choosing another source still shows the uploaded sheet.

## Backport to 25.1

It has to build on `import_checksum_columns_25_1`, which keeps the cells in place when a column is ignored (#25257). On plain `release_25.1`, an ignored column would shift the values of the columns after it.

Expect conflicts in `rule_target_column_specification.yml`, `rule_target_columns.py`, `rule_target_models.py` and the tests. The server conflicts are only about comments and type annotations. The client tests there use Jest, and the browser tests for workbooks don't exist. This was tried with the original scope only, not with the expansions.

## Merging

| Branch | New conflicts through this branch | To do |
| --- | --- | --- |
| `dev` | `SampleSheetGrid.vue` | Keep both imports |
| `fetch_import_failures_26_2` | `BuildFileSetWizard.test.ts` | Keep both sides. Also see below |
| `import_checksum_columns_25_1` | none | In `attachExtraMetadata`, its case for `tags` must cover all three tag types. The [second evaluation](earlier_drafts/2/scope_evaluation.md) has the code |
| `sample_sheet_unique_identifiers_25_1` | none | Take `name` out of the allowed types in `_read_extra_column_headers`, so that the message names these columns |
| `rule_builder_metadata_url_25_1`, `upload_list_unique_names_26_1` | none | |

Two changes for `fetch_import_failures_26_2` that Git doesn't point out:

- **`RuleCollectionBuilder.vue`:** the line that reports `validInput` in `created` has to report `readyToCreate`, like the watcher there.
- **`test_workflow_run.py`:** the new sample sheet test uses `grid_cell(column_name=...)`, which that branch calls `cell(column_identifier=...)`.

## Hardening

| Step | Result |
| --- | --- |
| Normal reviews | [Three](subagents/initial_review.md), one for each scope. Everything that needed action was fixed |
| [Test challenges](test_challenges_debrief.md) | Three rounds |
| [Browser test polish](polish_e2e_tests_debrief.md) | Three rounds |
| Performance | Not applicable: no queries, endpoints or polling. Long headers were measured, and the time grows in step with the length |
| [Codex](codex_review.md) | Three rounds, two fixes |
| [Code quality review](thermo_nuclear_review.md) | Three rounds |
| [Refactoring of the base](baseline_refactor.md) | One small commit |
| [Screenshots](screenshot_debrief.md) | Four, all as expected |

## Checks

| Check | Result |
| --- | --- |
| Python tests of both parsers and the headers | 254 pass |
| Client tests in `Collections` and of the rule builder | 138 pass |
| Every commit on its own | Python and client tests pass |
| Browser tests for workbooks, sample sheet and editor | 10 pass with Playwright and 10 with Selenium, on the final head |
| `vue-tsc` | No errors |
| mypy, ruff, black, isort, eslint, prettier | No errors in changed files |
| CI on the fork | Two workflows passed, the others were still queued when this was written |

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/workbook_header_words_26_2/differential-review/snapshots/20270102T033437Z-hardening-bbec37c3ae39.json
  hardening @ bbec37c3ae39 vs origin/release_26.2 (merge-base 6452a70cad88)
  since 20270102T015536Z-implementation-7b58f82a3c11:
    commits: 1 same, 1 rebased, 4 changed, 2 new, 1 dropped
    hunks:   59 carried, 7 changed, 5 new, 1 dropped
    new     a6b02f2b50c2 List the metadata columns of import sheets by type
    changed dd9d59560b4d Match the headers of import sheets by whole words (0 differing hunks)
    changed bfd392d362af Keep the links and identifiers of a sample sheet with extra columns (0 differing hunks)
    changed 173546f6a537 Say which columns of an import sheet Galaxy ignores (0 differing hunks)
    changed 8b9b2104dc5e Send the group and name tags of a sample sheet (6 differing hunks)
    new     bbec37c3ae39 Read a second import workbook by its own headers
```
