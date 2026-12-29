Run via Fable 5.2 (claude-fable-5-2) at low effort.

No refactoring of the base branch was performed.

## Why the history was left alone

The branch stays at two commits on `origin/release_26.2` (fe84c387a65): `3cd9cb02249` "Baseline tests ..." and `39580f6766b`, the fix. Two candidates were weighed.

### A shared row-reading helper ahead of the fix

The idea was a first commit adding `read_data_rows` to `workbook_util.py` with the base's stop-at-first-blank behavior, called from both `_load_row_data` loops, and a second commit changing what the helper does. It was rejected as an artificial split, for three reasons.

- **The two base loops do not stop on the same condition.** The fetch loop stops on `index_of_first_uri >= len(row) or not row[index_of_first_uri]`. The sample sheet loop stops on `not row[0]` with no length guard, so an empty line in a text sample sheet gives a zero-length row and raises `IndexError` (read from the code, not run). A shared helper would either turn that crash into a silent stop, which changes base behavior, or carry a flag that exists only to preserve a bug the next commit removes.
- **Nothing of the intermediate helper would survive the fix.** The fix replaces its signature (adding `identifying_column_indexes` and `required_column_title`), its whole body, its docstring and its emptiness test (the base treats `0` and `False` as blank; `_is_empty_cell` does not). Only the name and the `for row in data_rows:` line at each call site would carry over.
- **Both call sites would be edited in both commits.** The fix would still touch each `_load_row_data` to pass the new arguments, so it would not shrink to a change in one place.

The intermediate helper would also be code that is in neither the base nor the final tree, written only to create a commit and covered by no test of its own.

### Test helper extraction

There is nothing to move. The helpers the baseline tests use (`_xlsx_base64`, `_text_base64`, `_write_rows`, `_generated_list_workbook`, `_generated_workbook`, `_parse_payload`) are already in the "Baseline tests" commit. The two helpers the fix commit adds (`_fetch_workbook_base64`, `_parse_for_collection_payload`) are used only by tests of the new behavior, and they are new code rather than extractions from existing tests.

## State

No commits were created, amended or reordered, and no tests were run for this step. `git diff 39580f6766b HEAD` is empty because HEAD is still `39580f6766b`.
