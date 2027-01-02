# Implementation debrief

An empty cell in an optional column no longer stops the import of a sample sheet. It is stored as no value, `null`, as from an Excel file. If the column accepts empty text, it stays `""`.

Head `923b9c7cd6e`, 10 commits on `release_26.2`, about 140 lines of code added without tests.

## Questions for John

The coordinator decided these, not John:

1. **Is `release_26.2` the right base?** I think so. The bug is in 25.1 too, but #25540 rewrote this part of the parser for 26.2.
2. **Should an empty cell be `null` only where the column doesn't accept `""`?** I would keep it. Plain text has always been `""` from text, and `null` stops some steps of **Apply rules**. Plain text from Excel stays `null`, so the two kinds of file still differ there.
3. **Should a yes or no cell that is left alone in a sheet of links stay `false`?** It says "no" for a sample nobody answered for. I think `null` is better, as an empty cell of a table gives that. It changes what is stored today, so it is not in this branch and could go with row K.
4. **Should the server's check stay strict,** so that the API refuses `""` for a number? I would keep it. A client can send `null`.

New from the expansion:

5. **May a cell that is missing from a text file lose the default of its column?** This is only about sheets for an existing collection, and optional columns. A missing cell took the default, and now it is empty. An empty cell in the file, and any Excel file, already gave no default. I would keep it and name it in the PR.

## What changed

| Where | Change |
| --- | --- |
| `sample_sheet_util.py` | `accepts_empty_text` asks the server's own check whether `""` is valid for a column |
| `sample_sheet_workbook.py` | `_column_value` chooses the value of each cell. Optional cells that a short row lacks count as empty |
| `emptyCells.ts` | The same rule for the sheet in the browser |
| `workbooks.ts`, `useSampleSheetGrid.ts` | Use it for cells that are left alone, and for cells that are emptied |
| `sample_sheet_empty_cells_spec.yml` | One list of columns that tests both sides |

The [first debrief](initial_implementation_debrief.md) has a table of each kind of column before and after.

**For row K:** a cell may be empty if its column is optional or accepts empty text. `acceptsEmptyText` in `emptyCells.ts` has to be exported for that. It is also false when the browser can't tell, so don't refuse a required cell because of it.

## Process

- **One scope expansion** of two: [cells missing from short rows](implementation_rescope_debrief.md). The [second evaluation](scope_evaluation.md) keeps the scope.
- **Hardening ran twice,** before and after the expansion: [tests](test_challenges_debrief.md), [browser tests](polish_e2e_tests_debrief.md), [Codex](codex_review.md), [code quality](thermo_nuclear_review.md) and scope. The first round is in `earlier_drafts/1/`. The last commit, docstrings and two merged branches from the second round, had no review of its own.
- **Performance** wasn't challenged, as [nothing it looks at changed](performance_challenges_debrief.md).
- **The history isn't restructured,** because the branch was already pushed. [baseline_refactor.md](baseline_refactor.md) has a possible split.

## Checks at `923b9c7cd6e`

| Check | Result |
| --- | --- |
| Parser and the server's check | 186 passed |
| Client, `Collections` | 167 passed |
| Browser tests, Playwright and Selenium | 2 passed with each |
| `vue-tsc`, black, isort, ruff | Clean |
| mypy on the changed modules and their tests | One error, in `notification.py`, which the branch doesn't touch |
| CI on the fork | On 2027-01-02 no job had failed. Playwright, Integration and first startup were still waiting, and API tests, Integration Selenium, Tool Shed, packages and docs were running. The unit tests passed. On an earlier commit, the release script test failed, as it does on every branch of the fork |

## Merging with other branches

| Branch | Conflicts |
| --- | --- |
| `release_26.2` | None |
| `sample_sheet_table_headers_26_2` (row I) | Imports in `sample_sheet_workbook.py` and its test, and one helper in `workbook_util.py` that both add. Keep `is_empty_cell_value` and drop `_is_empty_value`. In a trial merge, 226 parser tests passed, and a table of two samples with a short row was read correctly. An earlier trial also passed the client's tests. Browser tests weren't run on it |
| `fetch_import_failures_26_2` (row C) | None in the text, but it renames two selectors, so `test_sample_sheet_empty_cells.py` **would fail**. Change `grid_cell` to `cell`, `grid_cell_input` to `cell_input`, and `column_name=` to `column_identifier=` in those calls |
| `workbook_header_words_26_2` (row F) | None |
| `sample_sheet_unique_identifiers_25_1` (row D2) | Conflicts with `release_26.2` by itself, in the same six client files |

## Known limits

- **Small tables with a short row** are still refused with "Could not determine delimiter". Row I fixes that.
- **Expressions that only Python can read,** such as `(?i)^[a-z]*$`: an empty cell in the sheet is `null`, also if the column accepts `""`. Both are valid.
- **An allowed value that is only a space** can't be chosen from a file in an optional column, as the cell counts as empty.
- **Apply rules** can stop on `null` and on numbers from a sample sheet. That is an older bug, but easier to reach now. It deserves its own branch.
- **A `1` in an optional yes or no column** of a text file is read as "no". #25540 kept that on purpose.

## Snapshot

```
created .../differential-review/snapshots/20270102T134923Z-hardening-923b9c7cd6e6.json
  hardening @ 923b9c7cd6e6 vs origin/release_26.2 (merge-base 11dcd0b704f7)
  since 20270102T130855Z-implementation-a6b1b4869ce6:
    commits: 4 same, 0 rebased, 0 changed, 6 new, 0 dropped
    hunks:   13 carried, 3 changed, 8 new, 9 dropped
```
