# Code quality review

Run via Claude Opus 5.6 at low effort.

Nothing blocks the branch. I made two small changes to the server code of the two newest commits. Every sheet I compared is accepted or refused as before, but some refused sheets now show a more useful error first.

This is the second review. The [first one](../1/thermo_nuclear_review.md) covered the rule that matches headers, which hasn't changed.

## Changed

- **Pairs without names are refused before the rows are read.** This was checked after Galaxy had merged the two link columns into one, so the code had to dig the original headers out of a log entry for the error. The check now runs on the original headers, next to the other header checks, and that detour is gone.
  - **What users see:** if the first link is also missing in a row, the error is now about the headers. Before, users had to fill in the link first, and only then learned that the sheet can't be imported.
- **Sheets for an existing collection have their own branch in the code.** The list of allowed extra columns was worked out and then thrown away for them. Each of the two cases now stands on its own, with its reason.

## Left

- **`column_titles_to_headers` still returns three lists:** the headers, where each was found, and the ignored columns. With one list for the last two, both callers would have to sort it again.
- **The check for unsupported collection types stays after the merge.** Two list identifiers with an optional second link can be imported today, and would be refused if this check ran on the original headers. A comment now says so.
- **Both forms in the client stay as they are.** They get the names through one function and show them with one component. The component could read the server's log itself, but then it would depend on the API's format, and the forms would be no shorter.
- **No type field on log entries.** The client recognizes an ignored column by its `ignored_column_title`. A type field would be cleaner, but would change all entries in the API.

## Results

| Check | Result |
| --- | --- |
| Old and new parser on 23,382 small sheets | 22,127 the same. The other 1,255 are refused by both, with the header error first |
| Python tests of both parsers | 160 pass |
| Client tests in `Collections` | 131 pass |
| black, isort, ruff | pass |
| mypy on both parsers | no errors in them |

The client and the API didn't change, so eslint, prettier, `vue-tsc`, the schema and the browser tests didn't need to run.

<details><summary>The full review</summary>

**Scope:** `git diff origin/release_26.2...HEAD`, five commits up to `762a0f98fc9`, mostly the last two. The changes are in two fixup commits, `34c33060a56` and `6dfc1f1c280`.

**Verdict:** approve after finding 1, which is fixed. The branch pushes no file past 1000 lines. No existing function got a special case that belongs elsewhere.

### 1. `_validate_collection_type` did two jobs at the wrong time (fixed)

`lib/galaxy/tools/fetch/workbooks.py`

It refused pairs without a list identifier, and collection types that a workbook can't describe. The first needs the original headers, but ran after `_split_paired_data_if_needed` had replaced them. So `parse` chose between `split_data_log_entry.old_forward_column` and `old_reverse_column`, and `log_entry.from_columns`, and passed the result in. A log entry meant for the client had become an input of the validation.

`_infer_fetch_workbook_collection_type` gives the right columns if it is asked before the split. The check is now `_validate_pairs_have_list_identifier`, called from `_validate_parsed_column_headers`. The branch in `parse` and the `pair_columns` parameter are gone.

The second check can't move too. For `URI 1`, `URI 2 (Optional)` and two list identifiers, the type is `list:list:paired_or_unpaired` before the split and `list:list:paired` after it. The [Codex review](codex_review.md) led to the decision to keep accepting such sheets.

### 2. `allowed_types` was computed and then overwritten (fixed)

`_read_extra_column_headers` in `sample_sheet_workbook.py`

For `ModelObjects`, the set of common types was built first and then replaced by an empty one. It is now an `if` and `else`. The case itself belongs here: it is the only place that decides which extra columns a sheet can have, and `prefix_columns_type` is how the rest of the module tells the two kinds of sheet apart.

### 3. Three return values (left)

`column_titles_to_headers` in `rule_target_columns.py`

The alternatives:

- **One log with both kinds of entry:** both callers add it to `parse_log` in one line, but each then needs an `isinstance` filter to find the column positions.
- **A small class with three fields:** names the parts, but adds a type for two callers that unpack it at once. The three lists hold different types, so mypy finds a wrong order.
- **Without the headers:** each `InferredColumnMapping` has the same data as its header. The sample sheet parser could do without them, but the other parser changes them during the split.

### 4. How the client gets the list (left)

`getIgnoredColumnTitles` is the only code that reads the log entries. `forBuilder` calls it for the rule builder, so the titles are replaced together with the rows. `SampleSheetGrid.vue` computes them from the same property as its rows. Neither form keeps a second copy that could get out of step.

`getIgnoredColumnTitles` is in `fetchWorkbooks.ts`, which is otherwise about the rule builder, and the grid imports it from there. A file of its own for one expression isn't worth it.

### 5. The alert's key (left)

`IgnoredColumnsAlert.vue` uses its text as the key, so that a dismissed alert returns for other columns. It is unusual, but it is one line with a comment. Tracking the dismissal by hand would need a variable and a watcher.

### 6. Log entries without a type field (left)

The entries of `parse_log` are told apart by their fields. That was so before. `ignored_column_title` is named so that it can't be confused with `column_title` of a column that was read.

### 7. Existing things nearby (left)

- `parse` infers the collection type twice after the split, once to ask if there is one. With finding 1, it is inferred once more before the split. It is a short loop over the headers.
- `column_titles_to_headers` has both `column_type_` and `column_type`.
- `FetchPrefixColumn`, `HeaderColumn` and `ParsedColumn` have the same `name` property.

### 8. Tests

No test had to change. The tests for both errors check what the user reads, and not which function raises it.

</details>
