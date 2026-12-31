# Initial implementation debrief

Keyboard users can now leave a notebook cell's code. This describes the first version; the hint's wording and the scope changed later, see the [re-scope debrief](implementation_rescope_debrief.md).

## What changed

- `CellCode.vue` turns on Ace's own `enableKeyboardAccessibility`. Tab stops at the code, Enter starts editing, and Escape then Tab leaves. Tab still indents while editing.
- "Enter to edit, Esc then Tab to leave" shows under a cell while the focus is in its code. Ace already gives screen readers this in its labels, so the hint is hidden from them. Its line is always reserved, so cells don't jump.
- `tab_to` moved from the workflow editor tests to the shared Selenium mixin. The two sibling branches make the same move, so whichever merges later has a trivial conflict.

## Behavior to know about

- Tabbing into a cell no longer starts editing at once; it takes Enter.
- Ace's line number gutter is a Tab stop of its own.
- `fix_markdown_cell_menu_focus` adds the same `markdown_cell_editor` selectors and `data-description` on the editor switch, so expect a small conflict in `navigation.yml`.

## Tests

- New browser test `test_cell_code_can_be_edited_and_left_with_keyboard`: red before the change (no stop named "Editor content" could be reached), and passes on Playwright and Selenium after it.
- `vue-tsc` is clean.
- One Playwright run hung and then failed during registration, before reaching the test. The machine was under heavy load; the reruns passed.

## Snapshot

```
created …/issue_25631_keyboard_notebook_cell_26_2/differential-review/snapshots/20261230T230111Z-implementation-a1ea30e33e85.json
  implementation @ a1ea30e33e85 vs origin/release_26.2 (merge-base 30c72493f837)
  first snapshot: 1 commit, 6 files, 10 hunks
```
