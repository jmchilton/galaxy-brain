Run via opus at high effort.

# Thermo-nuclear review, second round

Two changes, neither of which changes behavior. The refusal no longer touches the code that splits pairs: both now get the checksum columns from one function, which a new refactoring commit adds before the fixes. An unneeded fallback in the upload job is gone. Head `f385d77d472`, 11 commits.

## Not acted on

- **The three commits from 26.2** stay as they are.
- **Lowercase in two places** (upload job and `verify_hash`). Each covers something the other doesn't: the first what is stored, the second what was stored before.
- **`Landing/fetchModels.ts` has its own copy of the hash names.** They are right. `dev` rewrote the file and has a table there, `HASH_COLUMNS`. It and `HASH_FUNCTIONS` should become one when this is merged forward.
- **Two small helpers in `test_fetch_workbooks.py` encode text as base64.** One comes with a pick, the other with the baseline tests, which must be first. Merge them on 26.2.
- **Sample sheets send `MD5` and `SHA-…` keys, the rule builder a `hashes` list.** One form would be simpler, but it changes what 25.1 checks.

## Merging

- **`collection_bad_checksum_25_1` now conflicts in `data_fetch.py`**, since the commit for uppercase checksums. That branch collects the checksums of a file in a function, `_item_hashes`. The lowercase step belongs in there. Keeping only that branch's side would drop it, and `test_simple_path_get` would fail.
- **26.2 and `dev`:** `_validate_checksums_of_pairs` goes after `text_rows` is set and takes `text_rows`. The refactoring commit adds no conflict.

## Checks

- At each of the 11 commits, the parser and upload tests pass. So do the client checksum tests, at each commit that changes the client.
- On the head, `test_rules_workbook_with_sha256_column` passes with Selenium, and so do the 26 materialization tests. The client is the same as at `716121ca84c`, so it wasn't rebuilt.
- black, isort, ruff and mypy pass on the changed files.

<details>
<summary>Full review</summary>

Reviewed: `git diff origin/release_25.1...716121ca84c`, 18 files, 431 lines added and 49 removed.

### 1. Refusing and splitting each worked out the checksum columns (fixed)

`_validate_checksums_of_pairs` and `_split_paired_data_if_needed` ask the same question: which columns are there for each type of checksum, and are there two? Each had its own loop over a shared list of types. The commit for the refusal also had to edit the split, although it must be easy to drop.

`_hash_columns_by_type` now returns the groups. The split takes the groups of two, and the refusal looks at the others. This removes the constant, one loop and a type annotation. The function comes in a refactoring commit, so the refusal only adds lines.

### 2. A fallback for a case that doesn't occur (fixed)

The upload job read `item.get("hashes") or []`. The request model does leave `None` there, but `replace_request_syntax_sugar` turns it into a list before the job is created. Checked with a request for links, deferred links and composite files. The line is back to what it was.

In the same way, the refusal read cells with `row.get(…)`. Since the pick for short rows, every row has every column, so it is `row[…]` now.

### 3. The refusal's test for a checksum (acceptable)

A pattern for hexadecimal digits looks like a special case, but it has a reason, which the comment gives: instructions of a generated workbook can be in a blank cell. 26.2 keeps such cells in added columns too (read only), so the pattern is needed there as well.

### 4. Uppercase checksums (acceptable)

The upload job is the right place to change what is stored. Every fetch request goes through it, with either form of checksum. A validator on the request model would need to cover five fields.

### 5. The table of hash functions (good)

`Record<ChecksumColumnType, HashFunction>` ties the column types and the names to the API schema. It removed four branches from the grid and a list with three wrong names from the rule builder.

### 6. `columnToRowKey` in the grid (good)

The grid uses the function that the rule builder's import already had, instead of a rule of its own.

### 7. `attachExtraMetadata` (acceptable)

Checksums read the cell of their own column, the other types the first column of their type. The first branch says why. Making them all alike would change which tags and names are sent.

### 8. Two parsers that read rows by position (acceptable)

The picks solve the same problem twice, once in each parser. 26.2 has since joined them in `read_data_rows`. Doing that here would only add conflicts with code that is already better there.

### 9. File sizes

No file crosses 1,000 lines. `RuleCollectionBuilder.vue` was over 2,000 lines before and gets slightly shorter.

### Verdict

Approved after points 1 and 2.

</details>
