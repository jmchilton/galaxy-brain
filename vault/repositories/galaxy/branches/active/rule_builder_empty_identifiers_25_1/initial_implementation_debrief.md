# Initial implementation debrief

_This describes the first version. The [implementation debrief](implementation_debrief.md) describes the branch as it is now._

The rule builder now refuses to import rows whose list or paired identifier is empty. It names the column and up to five rows by position and link: `Column B has no identifier in row 2 (https://example.org/s2.txt). Add the missing identifiers to your data or filter out these rows.`

## Choices

- **Base `release_25.1`.** It is the oldest supported release with the bug, and the fix is small and only in the client. The parser and the API are unchanged.
- **Rows are checked after the rules**, so a row can be filtered out or its identifier made with a rule.
- **Empty means no cell, no text or only spaces.** Pasted rows with fewer cells than the others are filled up to the same length first. Otherwise a rule that adds a column puts its value into the identifier column of a short row, which then looks filled in.
- **Paired indicators are checked too.** The import refused an empty one already, but only after the click and without naming the row.
- **Apply Rules isn't checked.** It has always accepted empty identifiers, and its table is only a preview.

## Found on the way

"There is an error with one of your rules." didn't appear, and the button stayed enabled, when a rule failed: the rule's error is set after the check has read it, and Vue doesn't notice. The new check depends on this, so it is fixed in its own commit. Apply Rules now also refuses to save right after a rule fails on the chosen collection. Before, it did so only after the next change.

## Tests

- `RuleCollectionBuilderIdentifiers.test.js`, a new Jest file. It is separate because `RuleCollectionBuilder.test.js` exists from 26.0 on. Two of its tests are in a "Baseline tests" commit.
- `test_rules_rows_without_identifier` in `test_uploads.py`: message, disabled button, filter, and the identifiers of the imported collection.

## Merging forward

- **26.0 to 26.2:** no conflicts. The Jest file must be ported to Vitest in the merge (imports from `vitest`, `vi` for `jest`, `@tests/vitest/helpers`).
- **`dev`:** one conflict, in the import lines of `RuleCollectionBuilder.vue`.

## Snapshot

```
created differential-review/snapshots/20270101T113120Z-implementation-82fcac514ff8.json
  implementation @ 82fcac514ff8 vs origin/release_25.1 (merge-base a8120bf2f917)
  first snapshot: 3 commits, 7 files, 14 hunks
```
