# Review of the implementation

Six of ten findings are fixed on the branch. The others are problems that 25.1 has anyway, or need no change.

Fixed:

- A text row without its last cell gave a `KeyError` in the new check.
- Cells with only spaces count as blank in the rule builder, the sample sheet and the new check.
- The check also refuses three checksum columns of a kind beside two links.
- Its message fits two single columns of different kinds.
- The sample sheet uses the shared table of hash functions instead of four branches.
- The sample sheet test uses MD5, because 25.1 doesn't check SHA columns of sample sheets.

Not acted on:

- **Cells shift after a column that Galaxy doesn't know.** `List Identifier,URI,Notes,MD5` uses the note as the checksum. Fixed for rule-based import in 26.2 (`b77a8ae2f33`). In 25.1 to 26.1 it now also affects SHA columns.
- **A second `Tag` column in a sample sheet isn't used.** Same as before, but the grid now shows its real values.
- **Uppercase checksums fail their check.** Same as before, in the server.
- **A pair without its second link** still can't be imported without a rule that filters it out. The test doesn't claim otherwise.

<details><summary>Full review</summary>

Reviewed at `bb930ddfced`, before the fixes. Client tests and `test_fetch_workbooks.py` passed. Against the components of `release_25.1`, the five tests of the bugs failed and the three baseline tests passed.

1. **A short text row gives a `KeyError`** (`workbooks.py`, last commit; run). The import failed before too, but with a message in the client. Use `row.get(...)`.
2. **Blank means different things in three places** (run). The rule builder trims, the refusal and the sample sheet test truthiness.
3. **The refusal misses three or more checksum columns of a kind** (run).
4. **The message is wrong for two different kinds**, such as `MD5 forward` and `SHA1 reverse`.
5. **`HASH_FUNCTIONS` isn't reused in `SampleSheetGrid.vue`**, which has four parallel branches with the same names.
6. **The pair test uses a checksum that 25.1 ignores.** The API model turns `SHA-256` into `SHA256`, and `data_fetch.py` looks for `SHA-256`. Use MD5, and state the exclusion in the PR.
7. **The test for rows with one link filters out a row that can't be imported.** The rule builder sends its empty link as `http://`, on the base too. Fine as a guard.
8. **An unknown column shifts the cells after it**, in both parsers (run). `dev` has a fix for fetch workbooks (`b77a8ae2f33`).
9. **A second `Tag` column in a sample sheet is dropped** (run), as before.
10. **Uppercase checksums fail** (read). `verify_hash` compares exactly.

Merging forward conflicts in imports of `RuleCollectionBuilder.vue` and in `SampleSheetGrid.vue`, which was rewritten in 26.2. The test "applies workbook metadata to the forward or reverse URL its column names" has to change there.

</details>
