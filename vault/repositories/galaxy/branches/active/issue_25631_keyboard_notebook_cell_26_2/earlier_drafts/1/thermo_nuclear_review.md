Run via Opus 5.6 at high effort.

# Thermo-nuclear code quality review

No code changes: nothing structural to fix, and none of the smaller comments was worth a change here.

Not acted on:

- **`tab_to`'s `direction` is a plain `str`:** a typo such as `"backward"` silently tabs forward. The helper has to stay the same on all three branches, so this needs one decision for all of them.
- **Merging forward to `dev`:** `MarkdownEditor.vue` will conflict, because `dev` replaced the editor switch with `GRadioGroup`. Keep the `data-description` on the new component, and check that `editor_mode_button` still finds its label.
- **Ace's class names in `showKeys`:** they are Ace internals, but Ace has no event for focus on the code area. The browser test fails if they change.

<details>
<summary>Full review</summary>

**Verdict: approve.** The fix uses Ace's own option instead of a custom key handler, which is the simplest form available. This was a source read. No browser was run.

## Structure

- **Simpler alternatives:** I looked for a way to drop `showKeys`.
  - Ace's `focus` and `blur` events only cover the text input, so the code area would still need its own listener.
  - A CSS-only version needs two hint elements and `:has()` rules on the same Ace classes.
  - One `focusin` handler and one ref is less code than either.
- **Layer:** the hint belongs in `CellCode.vue`. That component owns Ace, and `CellWrapper.vue` doesn't need to know about it.
- **`tab_to`:** the shared mixin is the right home, and the workflow editor's copy is gone. The old callers match as before, since matching on part of the label is still the default.
- **File sizes:** no file crosses 1,000 lines. `framework.py` was already at about 1,675.

## Comments

1. **`framework.py`, `tab_to`:** `direction: str` accepts anything, and everything except `"backwards"` means forward. `Literal["forward", "backwards"]` would let mypy catch a typo. All current callers are correct.
2. **`MarkdownEditor.vue`:** a trial merge with `origin/dev` conflicts here. `dev` swapped `BFormRadioGroup` for `GRadioGroup`, whose markup comes from a separate package that I didn't check. `fix_markdown_cell_menu_focus` adds the same attribute and selector.
3. **`CellCode.vue`, `showKeys`:** it matches `.ace_text-input` and `.ace_scroller`. If Ace renames them, the hint disappears without an error, but the keys still work.

## Checked and fine

- Moving between Ace's parts fires `focusout` and then `focusin`, and Vue renders once, so the hint doesn't flicker.
- The browser test's helpers are used more than once and stay in the test class that needs them.
- Trial merges show no conflict over `tab_to` with either sibling branch. The initial debrief expected one.

</details>
