# Review of the second scope expansion

Run via Claude Opus 5.6 at low effort.

**Verdict:** both fixes do what they should, and both have a test that fails without them. One thing is worth changing before merging: **Import** can still be enabled for a collection without a name (1). The rest is small.

Reviewed: `614567fe802` (tags) and `7b58f82a3c1` (second workbook), then the whole branch once.

## To fix in this branch

### 1. Import stays enabled for an unnamed collection after going back (medium)

`client/src/components/Collections/BuildFileSetWizard.vue`, `handleUploadedData`, and `created` in `client/src/components/RuleCollectionBuilder.vue`

The rule builder reports its state when it is created only if it is valid. The branch makes up for that by setting `ruleState` to false, but only after an upload. The same happens without an upload:

1. Upload a sheet for a collection and enter a name. **Import** is enabled.
2. Click **Back**, then **Next**. The rule builder is new and the name is empty.
3. **Import** is still enabled, although the form says "Name the collection."

I reproduced this in a component test. It is an older bug, and the cause is the same as the one that the branch works around.

**Suggestion:** report the state always, and drop the reset and its comment from the wizard.

```js
// RuleCollectionBuilder.vue, created()
this.$emit("validInput", this.validInput);
```

With this change, every upload sequence I tried gives the same result as now, and **Import** is disabled after step 2. `ListWizard.vue` has the same listener and gets the same fix. `fetch_import_failures_26_2` changes the rule builder too, so check that merge.

### 2. The error of a failed upload stays after the next one works (low to medium)

`handleWorkbook` in `BuildFileSetWizard.vue`

Upload a sheet that Galaxy refuses, correct it, and upload it again. The new sheet is shown, but "There was an error processing the file" is still above it. I reproduced this too.

It is an older bug. But the branch explains more refusals and asks users to correct the sheet, so more of them will see it.

**Suggestion:** `uploadErrorMessage.value = undefined;` at the start of `handleWorkbook`. `SampleSheetWizard.vue` does exactly this.

### 3. Tags separated by semicolons lose their prefix (low)

`attachExtraMetadata` in `client/src/components/Collections/sheet/SampleSheetGrid.vue`

The server separates tags at commas and semicolons, the grid only at commas. `treated; day1` in `Group Tag` is stored as `group:treated` and a plain `day1`.

**Suggestion:** `split(/[,;]/)`. All tests of the grid pass with it.

### 4. The check of the column's index isn't tested and has almost no effect (low)

`extraColumnTypeIndex === 0` in the same function

Without it, all 22 tests of the grid pass. It stops the first tag from being sent twice for `Tag` and `Tag 2`, but the server applies each tag only once anyway.

**Suggestion:** remove it. That also makes the merge with `import_checksum_columns_25_1` simpler. Otherwise, add a second tag column to the test.

## Texts

- **Docstring of `test_collection_input_sample_sheet_from_workbook_with_extra_columns`:** it only says what extra columns don't do. The test now also checks that group and name tags arrive.
- **Commit message of `7b58f82a3c1`:** say that a second workbook discards the rules and the collection name that were entered. Users will notice this.
- **Comment at `workbookUploadCount`:** in "so each workbook gets a new one", "one" could be the mapping. Better: "so each workbook gets a new rule builder."
- **"Both import forms now name the columns that Galaxy does not use" (`dada253dcdb`):** not true for a second `Tag` or `Group Tag` column of a sample sheet. It isn't used and isn't named, and the grid shows the first column's values in it. This is left to `import_checksum_columns_25_1`, so mention it in the PR as a known gap.

## Tags: what is stored

I ran the server's tag parser on what the grid sends.

| Cell | Column | Stored | Rule-based import |
| --- | --- | --- | --- |
| `1` (a number in Excel) | `Group Tag` | `group:1` | Same |
| `day:1` | `Group Tag` | `group:day:1` | Same |
| `a=b` | `Group Tag` | `group:a=b` | Same |
| `a, b` | `Group Tag` | `group:a`, `group:b` | `group:a` and a plain `b` |
| `treated; day1` | `Group Tag` | `group:treated` and a plain `day1` | Same |
| empty | `Group Tag` | nothing | A tag called `group` |
| `#liver` | `Name Tag` | `name:#liver`, shown as `##liver` | Same |
| `group:treated` | `Group Tag` | `group:group:treated` | Same |
| `#liver` | `Tag` | `name:liver` | Same |

- **Numbers** can't break the import. The server turns the cells of extra columns into text.
- **`#liver` and `group:treated`** are plausible things to write in these columns. The result is ugly, but the same as in the rule-based import. Leave it, or change both forms in an issue of its own.
- **Pairs:** both files get all tags, and a lone file gets them too.

## Second workbook: what I tried

I mounted the wizard with the real rule builder and a mocked server, and compared with the code before the commit.

| Step | Mapping | Import |
| --- | --- | --- |
| Datasets | Own | Enabled |
| Datasets again | Own | Enabled |
| Then a list | Own. Before: still the one of the datasets | Disabled, as it has no name |
| Name entered | Kept | Enabled |
| Failed upload | Kept, with name and alert | Enabled |
| Then datasets | Own | Enabled. The old error is still shown (2) |
| A named list, **Back**, **Next** | Kept, name lost | **Enabled, should be disabled** (1) |

By reading, and for the first two from how Vue 3 works, not tested:

- **`collectionCreator`** points to the new rule builder, as Vue clears the old reference before it sets the new one.
- **The old rule builder** can't report a state after it is replaced.
- **Uploading in an earlier step** creates the rule builder as before.
- **The same file again** works, because the file input is cleared before it opens.
- **A second upload while an import runs** replaces the rule builder that waits for it, so the message that the data was imported doesn't appear. `fetch_import_failures_26_2` hides the icon during an import.

## Tests

- **Tags:** the new test fails without the change, and also if empty parts are kept.
- **Second workbook:** by reading, the browser test fails without the new key (the list identifier is read as a name) and without the reset of `ruleState` (**Import** stays enabled).
- **Missing:** the scope evaluation also asked for a test in `BuildFileSetWizard.test.ts`. It would be a good place for 1 and 2. The real rule builder needs `SaveRules` and `localStorage` replaced there.

## The whole branch

The parts fit together. The header rule, the types that extra columns can have, the alert and the help sheets agree, and all three types of tags that the help sheet offers now reach the datasets. I found no outdated comments apart from those under Texts.

160 Python tests pass in the two workbook files, and 22 in `SampleSheetGrid.test.ts`.

Not run: servers, browser tests, the type check, and an import of an unnamed collection. The experiments ran in a copy outside the worktree, where nothing was changed.
