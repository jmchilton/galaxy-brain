Run via Claude Fable 5.2.

No refactoring of the base branch was performed.

## Why

The branch is 6 commits on `origin/release_26.2` at `fe84c387a65`, head `ef5e3212105`, with the "Baseline tests" commit `fae9647b672` first. History was not rewritten, so the tree is unchanged.

The non-test change is almost entirely new code: `cell_value_to_text` and `_duration_to_text` in `workbook_util.py`, `_text_columns_to_text` in `sample_sheet_workbook.py`, and `_cells_to_text` in fetch `workbooks.py`. None of it restructures code that exists on the base. I looked at each place where existing code was reshaped:

| Candidate | Decision |
|---|---|
| `_match_rows_to_column_types` in `sample_sheet_workbook.py` (commit `ef5e3212105`) | Not moved. On the base it would wrap a single `if not workbook.typed: _normalize_rows(...)` used at one call site. The function exists to choose between two passes, and the second pass is the fix. Its second call site, in `parse_workbook_for_collection`, is a behavior change from `1a26534b837` (text workbooks for an existing collection now get typed values), not a refactor. |
| `text_rows = _cells_to_text(raw_rows)` as its own step in fetch `parse` | Not moved. It only tidies a line the fix itself added. |
| `value` renamed to `title` in `read_column_header_titles` | Not moved. The rename follows from the value now passing through `cell_value_to_text`; alone it is a one-word rename. |
| `parse_fetch_workbook` in `lib/galaxy_test/base/populators.py` | Not moved. It is a new test helper with no caller on the base (nothing in `lib/galaxy_test` or `test/` posted to `tools/fetch/workbook/parse` there), so there is no duplication for it to replace. |

Squashing or reordering the follow-up commits is outside this process and was not done.

## Checks

- `git status` clean, head still `ef5e3212105fd87be09870165475ea980cf8c280`.
- `pytest -p no:postgresql -q test/unit/app/tools/test_fetch_workbooks.py test/unit/data/dataset_collections` at head: 165 passed.
- The baseline tests were not re-run at `fae9647b672`, since that commit is untouched.
