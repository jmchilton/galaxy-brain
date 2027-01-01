Run via opus at high effort.

# Thermo-nuclear review, third round

One change: the sample sheet grid reads the cells of checksum and tag columns in one place instead of two. Users see one tiny difference: a `Tag` cell with only spaces adds no tag, where it used to add an empty one. Head `e74afd2f9d8`.

The branch's own browser test doesn't open the sample sheet grid. The two older ones that do were run afterwards, and pass.

## Not acted on

- **The picks from 26.2** stay as they are.
- **The `dataDescription` prop of the hidden file input** exists only for tests. The attribute could go on the label around the input, without a prop. But 26.2 and `dev` have exactly this prop, so it stays the same here.
- **`Landing/fetchModels.ts` has its own copy of the hash names.** `dev` has rewritten that file. The two tables should become one when this is merged forward.
- **The refusal** has two small functions inside it. They are fine there, and the commit stays easy to drop.

## Checks

- 68 Python tests of both parsers, the shared workbook code and the upload job pass, and the 10 client checksum and grid tests.
- `vue-tsc`, ESLint and prettier pass. After those tests only two comments changed.
- The refusal, `8aa31ac96fb`, reverts without conflicts. The 46 remaining parser and workbook tests pass then.

<details>
<summary>Full review</summary>

Reviewed: `git diff origin/release_25.1...928f34745fe`, 20 files, 562 lines added and 57 removed.

### 1. Two ways to read a cell in `attachExtraMetadata` (fixed)

Checksums and tags both count in every column of their type, and both can be numbers in Excel. The fixes for them came at different times, so each branch had its own conversion of its own cell, and tags had a nested condition. Now the loop reads two values, each with a comment:

- `extraValue`, from the first column of the type, for metadata a file has only once
- `ownText`, from the column itself, for checksums and tags

Reading everything from its own column would remove `extraValue`, but a second `Genome` or `Name` column would then win over the first.

### 2. The sample for guessing the delimiter (good)

`_sniff_sample` uses `iter_start_of_line`, which Galaxy already has, and only adds when to stop. The commit that limits the line length changes one constant and the docstring.

### 3. `attemptCreate` waits for its request (good)

Both functions it calls are `async` already, so waiting for them is the missing half. An error now reaches the caller.

### 4. Hash functions in a typed table (good)

One table, checked against the API schema, serves the grid and the rule builder.

### 5. `_hash_columns_by_type` (good)

The split and the refusal ask the same question of the headers and now share the answer. The refusal only adds lines.

### 6. Lowercase in two places (acceptable)

The upload job changes what is stored. `verify_hash` also covers checksums stored earlier.

### 7. Positions as a list beside the headers (left, from 26.2)

`_load_row_data` takes `column_headers` and `column_indexes`, two lists that must match. The sample sheet parser takes the mappings, which hold both. 26.2 has since joined the two parsers.

### 8. File sizes

No file crosses 1,000 lines. `RuleCollectionBuilder.vue` was at 2,146 and is now at 2,143.

### Verdict

Approved after point 1.

</details>
