Run via Claude Opus 5.6 at the session's default effort.

**No refactoring of the base branch was performed.**

The branch is already pushed, and putting refactorings under the fix would need a force-push, which isn't allowed. Nothing was committed or edited.

Two small parts of the branch could go first as refactorings. They would make the fix easier to read, but the branch is fine without them. Checked at `5b51132b33a` against `11dcd0b704f`.

## The possible split

1. **Baseline tests**, `4d0ac869703`, as it is. They pin most of what the two refactorings must keep.
2. **Refactoring, server:** choose the value of a cell in one function.
3. **Refactoring, client:** make `initialValue` flat.
4. **The fix**, with its tests: the rest of `1874a29c9e5`, `a6b1b4869ce`, `380c332b368` and `5b51132b33a`.
5. **Browser tests:** `8a68ea8e1c2` and `f0a4f02bbfa`, and the change to `test_sample_sheet_empty_cells.py` in `380c332b368`.

Commits 2 and 3 don't depend on each other.

### Commit 2: server

From `workbook_util.py`, the whole hunk: `is_empty_cell_value` is taken out of `_is_empty_cell`. Nothing else uses it until the fix.

From `sample_sheet_workbook.py`:

- In `_match_rows_to_column_types`, `column_definitions` replaces `typed_columns`, and the loop calls `_column_value`.
- `_column_value` is added without the check for empty optional cells:

```python
    if value is None:  # An empty cell of an Excel file, which is never empty text.
        return None
    if column_definition is None or _is_text_column(column_definition):
        return cell_value_to_text(value)
    return _typed_column_value(value, column_definition, boolean_from_text)
```

- `_typed_column_value` keeps `if not text and column_definition.optional: return text`. Without it, an empty optional yes or no cell of a text file would already change here, from `""` to `null` or false.
- The docstring of `_match_rows_to_column_types` stays as on the base.

**Behavior:** the same. I ran the base's code and this version on 372 combinations of column type, optional or required, kind of file and cell value, and found no difference. The one exception is a sheet with two columns of the same name and different types. The base uses the number or yes or no column for both, and this version uses the last one. The branch already does that.

**Left for the fix:** the import and use of `is_empty_cell_value` and `accepts_empty_text`, the removal of the early return in `_typed_column_value` with its `or ""` cleanup, and the docstrings.

### Commit 3: client

From `workbooks.ts`, `initialValue` with early returns in place of the nested `switch`:

```ts
    const { type, optional, default_value: defaultValue } = columnDefinition;
    if (defaultValue !== undefined) {
        return defaultValue;
    }
    if (type === "boolean") {
        // TODO!!!
        return false;
    }
    if (type === "int" || type === "float") {
        return optional ? null : 0;
    }
    return "";
```

**Behavior:** the same, from reading the code. Each type gives what it gave on the base, and a default of `""` or `null` is still returned. The baseline tests cover this, except for a default of `""`.

**Left for the fix:** treating a default of `""` as none, the call of `emptyOptionalValue`, and the new comments.

## What stays in the fix

- **`accepts_empty_text`, `emptyCells.ts` and the shared list of columns** are the new rule. The base has nothing like them.
- **The condition in `parseSampleSheetValue`:** it could be moved to a function first, but it has one caller on the base and the fix replaces the whole rule.

## If John wants it

It needs his approval for a force-push, or a new branch. The final code should be identical to `5b51132b33a`, which `git diff` can confirm. The unit tests should pass after each commit.
