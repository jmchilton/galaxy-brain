# Implementation debrief

**STATUS: READY.** Each checksum in an import sheet is checked against its own file. Three hardening rounds are done, and the third scope evaluation wants no change.

Base `release_25.1` (`a8120bf2f91`), head `e74afd2f9d8`, 19 commits, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/rule_builder_sha_checksum_columns/index.md) isn't filed.

## What it does

- **Rule-based import:** SHA1, SHA256 and SHA512 columns work. Files with a blank checksum cell aren't checked, instead of failing.
- **Sample sheets of pairs:** the second checksum column belongs to the second file. All `Tag` columns count.
- **Both:** a column with an unknown title no longer shifts the cells after it. Text sheets with long rows can be read. Checksums may be in capitals.
- **One checksum for two files** is refused in rule-based import, with a message that says what to add. This is the one deliberate change of behavior.

## Questions for John

| Question | My recommendation |
| --- | --- |
| Keep, drop or split off the refusal, `8aa31ac96fb`? Such a sheet imports today with deferred links, and with one `SHA512` column, which isn't checked. | **Keep.** At most one of the two files could pass. It reverts cleanly if you don't want it |
| Should the four commits from 26.2 and the line limit be a PR of their own? | **Yes, and first.** They help other sheets too and needn't wait. It takes two new branches; the steps are in the [scope evaluation](scope_evaluation.md#the-picks-from-262-a-pr-of-their-own). One PR works too |
| When to merge it? | **Right after `collection_bad_checksum_25_1`, with no release in between.** Alone, this branch lets a wrong SHA checksum in a collection end as an empty green dataset |
| Is `release_25.1` still the right base? | **Yes, while it takes PRs.** Its 12 months of security support ended in December. The next base would be 26.0 |

## Choices

- **The refusal looks at the rows.** Blank checksums pass, and so do second links that are all empty.
- **SHA columns of sample sheets** are sent, but the 25.1 server ignores them. `collection_bad_checksum_25_1` has the fix.
- **Checksums are stored in lowercase**, because Galaxy compares them as text.
- **Guessing the delimiter** looks at 8,192 characters of a line at most. The commit from 26.2 looks at 65,536, and the work grows with the length. 26.2 gets the same limit in a branch of its own.
- **The refusal isn't the last commit any more.** Six commits came after the branch was pushed, and pushed commits weren't rewritten.

## Scope

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [three commits from 26.2, and capitals](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](earlier_drafts/2/scope_evaluation.md) | Expanded: [the delimiter, and all tag columns](implementation_rescope_debrief_2.md) | [first expansion](alts/expansion_1.md) |
| [Third](scope_evaluation.md) | Stays | – |

## Merging forward

Trial merges of `e74afd2f9d8` with `git merge-tree`:

| With | Conflicts |
| --- | --- |
| `release_25.1` today | None |
| `collection_bad_checksum_25_1` | `data_fetch.py`. Take that branch's side, and let its `_item_hashes` return lowercase checksums |
| `rule_builder_empty_identifiers_25_1` | `test_uploads.py`: two tests in the same place, keep both. Its sketch for empty optional cells fits too |
| `fetch_import_failures_26_2` at `188ff10e03a` | The twelve files of 26.2 below. Two more conflict with plain `release_25.1` too |
| `release_26.0` | Imports of `RuleCollectionBuilder.vue` |
| `release_26.1` | The same, and `navigation.yml` |
| `release_26.2` | Twelve files: both parsers, `workbook_util.py`, `SampleSheetGrid.vue`, `RuleCollectionBuilder.vue`, `HiddenWorkbookUploadInput.vue`, `navigation.yml`, five test files |
| `dev` | The same without `navigation.yml` |

From 26.2 on:

- **Parsers, upload input and `file_set_wizard`:** keep theirs. Put the check of pairs after `text_rows` in `parse`, and the limit of 8,192 into their `_sniff_sample`.
- **`SampleSheetGrid.vue`:** `fetch_import_failures_26_2` changes the start of `attachExtraMetadata`, next to ours. Keep its shape, and read checksums and tags from their own column.
- **A test there must change:** "applies workbook metadata to the forward or reverse URL its column names" in `SampleSheetGrid.test.ts`.
- **Our new client tests** need Vitest, and the browser test needs `set_file_input`.
- **`dev` only:** `HASH_COLUMNS` in `Landing/fetchModels.ts` and our `HASH_FUNCTIONS` should become one table.

## Worth an issue

- A blank line in a text sample sheet raises an `IndexError` (25.1 to 26.1).
- Instructions in a generated workbook are sent as the checksum of a blank cell (all releases).
- A number in an Excel cell for text stops the import on 25.1. 26.2 reads it (`875d48d9842`).
- `Group Tag` and `Name Tag` columns are ignored in sample sheets.
- An empty Excel heading hides the columns to its right.

## Checks

| | Result |
| --- | --- |
| Unit tests | 94 Python and 10 client tests pass |
| API tests about fetching and checksums, with CI's strict check | 47 pass, 1 skipped; run at `8d7cfe9c09e`, and only client and test code changed since |
| Browser, Selenium, freshly built client, strict check | The new workbook test and the two older tests of the sample sheet grid pass |
| Types, lint, formatting | `vue-tsc`, ESLint, prettier, black, isort, ruff and mypy pass |
| CI on the fork | Not finished |

Not run: Playwright, which 25.1 doesn't support, and the performance step, as the branch has no queries, endpoints or polling.

Third round: [tests](test_challenges_debrief.md), [browser test](polish_e2e_tests_debrief.md), [Codex](codex_review.md), [code quality](thermo_nuclear_review.md), [baseline](baseline_refactor.md), [screenshots](screenshot_debrief.md).

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/import_checksum_columns_25_1/differential-review/snapshots/20270101T155018Z-hardening-e74afd2f9d87.json
  hardening @ e74afd2f9d87 vs origin/release_25.1 (merge-base a8120bf2f917)
  since 20270101T152946Z-implementation-8d7cfe9c09e5:
    commits: 15 same, 0 rebased, 0 changed, 4 new, 0 dropped
    hunks:   34 carried, 5 changed, 1 new, 0 dropped
    new     92f5f154f7d0 Wait for the request that the sample sheet grid builds
    new     c1b7de83fcb5 Simplify the tests of workbook parsing
    new     928f34745fec Show the checksums in the screenshot of the workbook import test
    new     e74afd2f9d87 Read the cells of extra sample sheet columns in one place
```
