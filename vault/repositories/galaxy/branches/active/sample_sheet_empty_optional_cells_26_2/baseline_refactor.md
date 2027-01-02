Run via Claude Opus 5.6 at the session's default effort.

**No refactoring of the base branch was performed.**

The branch is pushed, and putting refactorings under the fix would need a force-push, which isn't allowed. Nothing was committed or edited. Checked at `923b9c7cd6e` against `11dcd0b704f`.

Two small parts could go first as refactorings. They would make the fix easier to read, but the branch is fine without them.

## The possible split

1. **Baseline tests:** `4d0ac869703`, as it is.
2. **Refactoring, server:** choose the value of a cell in one function.
3. **Refactoring, client:** make `initialValue` flat.
4. **The fix**, with its unit tests: everything not listed elsewhere.
5. **Rows that end early:** `3b7337d6770` and `3b0868dd693` as one commit, with the paragraph about such rows in the docstring of `_match_rows_to_column_types`.
6. **Browser tests:** all of `test_sample_sheet_empty_cells.py`.

Commits 2 and 3 don't depend on each other.

### Commit 2: server

In `workbook_util.py`, the whole change: `is_empty_cell_value` is taken out of `_is_empty_cell`. Only the fix uses it elsewhere.

In `sample_sheet_workbook.py`, the loop of `_match_rows_to_column_types` calls a new function:

```python
    column_definitions = {c.name: c for c in payload.column_definitions}
    for row in rows:
        for column_name, value in row.items():
            row[column_name] = _column_value(value, column_definitions.get(column_name), boolean_from_text)


def _column_value(
    value: Any,
    column_definition: SampleSheetColumnDefinitionModel | None,
    boolean_from_text: Callable[[str, bool], bool | None],
) -> SampleSheetColumnValueT:
    """Return the value of a cell. URI, element identifier and extra metadata columns have no definition."""
    if value is None:
        return None
    if column_definition is None or _is_text_column(column_definition):
        return cell_value_to_text(value)
    return _typed_column_value(value, column_definition, boolean_from_text)
```

`_typed_column_value` keeps `if not text and column_definition.optional: return text`. Without it, empty optional yes or no cells of text files would already change here.

**Behavior:** the same for every cell a file can hold. I ran the base's code and this version on 572 combinations of column type, optional or required, kind of file and cell value. One differs, and can't occur: `None` from a text file, whose cells are always text. From reading the code, a sheet with two columns of the same name and different types can also differ: this version uses the last column, as the branch does, and the base uses the last one that isn't text.

**Left for the fix:** the check for empty optional cells in `_column_value`, `accepts_empty_text`, the early return and `or ""` cleanup in `_typed_column_value`, and the other docstring changes.

### Commit 3: client

In `workbooks.ts`, `initialValue` gets early returns in place of the nested `switch`:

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

**Behavior:** the same, from reading the code. The baseline tests cover it, except for a default of `""`.

**Left for the fix:** treating a default of `""` as none, the call of `emptyOptionalValue`, and the comments.

## What stays in the fix

- **`accepts_empty_text`, `emptyCells.ts` and the shared list of columns** are the new rule. The base has nothing like them.
- **The condition in `parseSampleSheetValue`** has one caller on the base, and the fix replaces it.

## If John wants it

It needs his approval for a force-push, or a new branch. `git diff` against `923b9c7cd6e` should be empty at the end, and the unit tests should pass after each commit.
