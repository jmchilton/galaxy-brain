# Thermo-nuclear review

Run via Opus 5.6 at high effort.

Acted on seven comments that make the table code smaller and the focus rings consistent. Only the focus ring of the cards looks different: it is thinner and closer to the card.

Not acted on:

- **The button laid over its container now exists three times** (`GCard`, `SelectableCard`, `GTable`): it is six lines of CSS each time. Sharing them means exporting styles from the `galaxy-ui` package, which it doesn't do today, or changing `GCard`.
- **`GTable.vue` has 1,351 lines:** it had 1,317 before this branch. Splitting it is a job of its own.
- **`tab_to_row` repeats the loop of `tab_to`:** `tab_to` has to stay the same on the three branches. Once they are merged, both could share one loop.
- **Six near-identical `SourceFrom*.vue` files, and hover borders set in four places:** as in the first round, these are separate cleanups.

<details>
<summary>Full review</summary>

**Verdict:** `rowButton` is the right shape. The table owns the button, and each caller names a column. The code around it was more complicated than needed in several places.

## Acted on

**1. `GTable.vue`: the row button's condition ran twice per cell.** Once for the button, once for a class whose only use was `position: relative`. The style now uses `td:has(> .g-table-row-button)`, as `GRadio` and `GButtonGroup` do, so the class and the `hasRowButton` helper are gone.

**2. `SelectionList.vue`: the label cell had been rearranged for no gain.** An `isFolder` helper allowed for encoded items that aren't leaves, but `basicEntryToItem` marks every one of them as a leaf. The cell is back to its layout on `dev`, and the rule is `!selectable && item.isLeaf`.

**3. `RemoteFilesUpload.vue`: it copied the shared column list to patch the column with the key `name`.** `remoteFileBrowserFields` now takes the `rowButton` rule as an optional argument.

**4. `DataLibraryUpload.vue`: a helper for `!item.isLeaf`**, while `RemoteFilesUpload` wrote the same rule inline. Both are inline now.

**5. `ResolutionIndex.vue`: columns were put together with a map, a condition and two splices.** They are now two plain lists, one per view.

**6. Focus rings used three different colors and sizes.** `SelectableCard` and the folder button now use the `--color-ring` token, 2px wide at a 2px offset, as the `galaxy-ui` README describes. `SelectableCard` no longer imports the theme's SCSS.

**7. The `galaxy-ui` README lists the exceptions to its focus ring rule.** `GTable`'s inset ring is one, so it is listed now.

## Not acted on

**8. The overlay button's third copy.** The first round said a third copy would justify sharing it. It does repeat, but the copies are on both sides of a package boundary and their focus styles differ: `GCard` highlights its content, `SelectableCard` has an outer ring and `GTable` an inset one.

**9. File size.** `GTable.vue` was over 1,000 lines before. The branch adds 34, half of them CSS.

**10. `tab_to_row` and `tab_to`.** They differ only in how they recognize the focused element.

## Checked, no comment

- The button has no click handler. Its click reaches the row, so the mouse and the keyboard run the same code.
- `aria-expanded` is passed as a string, because `@vue/compat` drops an attribute that is false.
- `rowValue` is the existing per-row helper with a more general name.
- The compiled CSS was checked: Vue's scoping keeps the `:has()` rule on the cell.

## Checks after the edits

The full client suite passes (7,401 tests) and `vue-tsc` is clean. No browser test was run after these edits.

</details>
