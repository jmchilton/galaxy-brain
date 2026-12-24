Run via claude-fable-5-2 at low effort.

One refactor commit was put between the baseline tests and the fix: `read_data_rows` now takes the column names by position and returns each row as a dict by column name, so the fix commit only changes how rows are read in `workbook_util.py`.

## History

| Commit | Subject |
| --- | --- |
| `3d5186b45d6` | Baseline tests for workbooks with many unrecognized columns (unchanged) |
| `394a8b44f22` | Have read_data_rows name the values of workbook rows (new, refactor) |
| `ba29dbfa4e1` | Read only the mapped columns of a workbook (the fix, was `6489711b842`) |

The tree at `ba29dbfa4e1` is identical to the tree at `6489711b842` (`git diff 6489711b842 ba29dbfa4e1` is empty). The rewritten branch is local only and has not been pushed, so the remote branch still ends at `6489711b842`.

## The refactor commit

The fix commit did two things at once. It moved the loop that turns a row into a dict by column name out of both callers and into `read_data_rows`, and it changed the reader protocol so that only the mapped columns are read. The first is a refactor that stands on the parent's code.

`394a8b44f22` holds that part:

- `read_data_rows` in `lib/galaxy/model/dataset_collections/workbook_util.py` takes `column_names_by_index: Mapping[int, str]` in place of `num_columns` and returns `list[dict[str, Any]]`. It still reads tuples with `iter_numbered_rows(max(column_names_by_index) + 1)` and still leaves a name out when a row is shorter than its column, as the callers' loops did.
- `_load_row_data` in `lib/galaxy/tools/fetch/workbooks.py` and in `lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py` pass the mapping and return the result. Both files are already in their final form in this commit.

Behavior is the same as the parent's: the reader, the blank-row checks and the order of keys in each row dict are untouched.

## The fix commit after the split

`ba29dbfa4e1` now changes only `workbook_util.py` (92 lines) and `test/unit/app/tools/test_fetch_workbooks.py`. It replaces `iter_rows` and the tuple rows with `iter_numbered_rows(column_indexes)` returning `MappedRow`, and adds the memory test. Its message and author date are those of `6489711b842`.

## Checks

`PYTHONPATH=lib pytest -p no:postgresql test/unit/app/tools/test_fetch_workbooks.py test/unit/data/dataset_collections/`:

- `394a8b44f22`: 170 passed.
- `ba29dbfa4e1`: 171 passed (the added one is the memory test from the fix).

ruff, black and isort pass on the three lib files at `394a8b44f22`. mypy reports no errors in those files that the parent or the final tree do not also have.
