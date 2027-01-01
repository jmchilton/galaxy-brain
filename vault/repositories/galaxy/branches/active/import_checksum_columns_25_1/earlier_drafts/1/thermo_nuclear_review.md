Run via opus at high effort.

# Thermo-nuclear review

One structural change: the refusal of one checksum for two files is now a validation step of its own in `parse`, not a side effect of splitting the pairs. It behaves the same. Head `433248f1d2f`, still 5 commits in the same order; only the last one changed.

## Not acted on

- **`Landing/fetchModels.ts` has its own copy of the hash names**, in two chains of `if`s, and its own `key()` that does what `columnToRowKey` does. Its names are right. `dev` has rewritten the file, so a cleanup belongs there.
- **Sample sheets still send `MD5` and `SHA-…` keys** while the rule builder sends a `hashes` list. One form for both would be simpler, but it changes what gets checked. See "For the scope evaluation".
- **The chain of metadata types in `attachExtraMetadata`** stays. This branch took the four checksum branches out of it; the other five do different things.
- **The size of `RuleCollectionBuilder.vue`** (2,143 lines). The branch makes it three lines shorter.

## For the scope evaluation

- **SHA columns of sample sheets could work in 25.1 to 26.2 with a small client change.** The fetch API ignores the `SHA-…` keys there, but it does check a `hashes` list, which the rule builder already sends. If the grid sent that list too, both imports would share one form. The proposal leaves SHA columns of sample sheets out. Read in the code, not run.
- **Second columns of other kinds in a sample sheet**, such as two tag columns. The grid now shows the second column's own cells, but the request still uses only the first column. Before, both showed the first column's cells, and an edit in either one counted. Now an edit in the second one has no effect.

## Checks

- Python: the 20 parser tests, black, isort, ruff and mypy pass.
- E2E: `test_rules_workbook_with_sha256_column` passes with Selenium on this head. The client wasn't rebuilt, because it didn't change.
- Client tests weren't run again, because no client file changed.

## Merging forward

The new call conflicts with 26.2 and `dev` in `parse`; the old place didn't. Keep their lines and add `_validate_checksums_of_pairs(text_rows, column_headers)` after `text_rows` is set.

<details>
<summary>Full review</summary>

Reviewed: `git diff origin/release_25.1...3c5f26d79f6`, 12 files, 319 lines added and 29 removed.

### 1. Validation hidden in a transformation (fixed)

`_split_paired_data_if_needed` turns one row with two links into two rows. The branch gave it an `else` in the loop that collects checksum columns to split, and that `else` could refuse the whole workbook. Three problems:

- A function that reshapes data also decided whether the data was acceptable. `parse` already has a place for that, right after the headers are read.
- The `else` also ran when the sheet had no checksum column of that kind. It only worked because `any([])` is false.
- The commit has to be easy to drop, but it was woven into a function that the other commits rely on.

Now `_validate_checksums_of_pairs(rows, column_headers)` stands beside `_validate_parsed_column_headers` and is called once from `parse`, before the split. It finds the pairs once, then looks at each kind of checksum. The split function is back to what it was, except that the list of checksum types has a name, `HASH_COLUMN_TYPES`, because two functions use it.

### 2. The table of hash functions (good)

`checksumColumns.ts` replaces a list with three wrong names. `Record<ChecksumColumnType, HashFunction>` ties both sides to the API schema, so a wrong or missing name doesn't compile. It is the right abstraction, and it removed four branches from the grid. The type guard has one caller, but without it the grid needs a cast.

A third copy is in `Landing/fetchModels.ts` (see "Not acted on").

### 3. `columnToRowKey` (good)

Exporting the existing function is better than building `type_1` again in the grid. The parser has the same rule as `HeaderColumn.name`.

### 4. `attachExtraMetadata` (acceptable)

Checksums are the only metadata that belongs to one file of a pair, and the first branch says so. Reading every column with `columnToRowKey` would look more uniform, but a second tag or info column would then replace the first, which is a change of behavior. `String(… ?? "")` is needed: a cell can be a number, and the row type is `unknown`.

### 5. Blank cells are handled in two places (acceptable)

The rule builder and the grid each trim a cell and skip it if it is empty. That is one line each, on different row types. A shared helper would be a wrapper around `trim`.

### 6. `dataDescription` on `HiddenWorkbookUploadInput` (acceptable)

In Vue 2 the attribute would reach the `<label>` without a prop. The prop is what 26.2 and `dev` have, so it is better to match them. It is optional here because the two other places that use the component don't pass it; on 26.2 it is required.

### 7. File sizes

No file crosses 1,000 lines. The grid and the rule builder get shorter.

### Verdict

Approved after the first point was fixed.

</details>
