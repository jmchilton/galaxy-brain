Run via Claude Opus 5.6 at high effort.

Six findings were fixed, among them triplicated diff markup, library column labels that could never be translated, and a lint error already on the branch; eight were left, mostly because they predate the branch, would change the design, or belong with the parent PR.

## Not acted on

- **24px written out in about 15 files.** A shared token would be better, but the checkbox and radio rules are in the parent PR (#25547) and others are older. Question for John.
- **`GCard.vue` is 1,264 lines (1,201 on the base).** It was already over 1,000. The new part is small and tied to the card's focus and click handling, so moving it out alone wouldn't help.
- **`GCard` handles Enter and Space itself, although its target is now a real button.** Letting the browser click would remove a branch, but list selection reads the modifier keys from the event, and I didn't check that every browser passes them on.
- **`selectedItems.ts` knows about the card's button through `data-item-click-target`.** Part of the open question of unifying `GCard` and `ContentItem`.
- **`ActivityBar.vue` has five near-identical item branches.** Older than the branch, which only re-indented them.
- **`ToolPanelLabel.vue` repeats its star and text for the plain and the collapsible label.** Four lines. Sharing them needs a dynamic element with conditional attributes, which is what the branch removed.
- **`DataDialogSearch.vue` has its own debounce.** `DelayedInput` doesn't filter on Enter or blur, which this search has to keep.
- **The gap beside the panel's drag handle is set in both `TextEditor` and `CustomToolEditorWorkspace`.** It belongs to the panel, but moving it there would change every panel.

## Noticed, not from this branch

Clicking a composite file inside an expanded upload batch should also collapse the batch, because the click reaches the outer card. Found by reading the code, not reproduced. Keyboard and screen reader presses don't do this.

<details><summary>Full review</summary>

Reviewed `git diff fb9c5c3aa8f 1b76fcb63a0`: 107 files. No file crosses 1,000 lines because of the branch.

| # | Finding | Outcome |
| --- | --- | --- |
| 1 | `PageRevisionView`, `ProposalDiffView` and `SectionPatchView` share a stylesheet but each keep a copy of the diff lines and counts. The copies had drifted: the two proposal views used `split("\n").slice(0, -1)`, which drops the last line of a page that doesn't end in a newline. | Fixed in `6f50af82c7f`. New `LineDiff.vue` and `LineDiffStats.vue`; `diffLines.scss` is gone. The last line now shows, with a test. |
| 2 | Both library `table-fields.js` files call `localize` in a module constant. The router imports them before the app sets its locale, so the labels were never translated. | Fixed in `79d4a2e21e0`. They are functions now, like `remoteFileBrowserFields()`. "Access" and "Actions" have no translations yet, so nothing changes on screen. |
| 3 | `GCard` computes its button's name from `slots`, which aren't reactive, so the name went stale when a title slot appeared later. | Fixed in `89bd1b72c28`, with a test. I did not look for a card that hits it today. |
| 4 | `GTable` added the fourth copy of the visually hidden rule in `packages/ui`. | Fixed in `db69e936220` with a mixin beside `focus-ring`. The compiled CSS of all four components is identical. |
| 5 | `LibrariesList.vue` failed eslint (`vue/attributes-order`) since `efac67294ba`. | Fixed in `8e8883db275`. |
| 6 | A stray code fence between the style blocks of `ContentOptions.vue`, older than the branch. | Removed in `c1fe88dd5d4`. |
| 7 | The 24px target size is a repeated literal. | Left, see above. |
| 8 | `GCard.vue` keeps growing. | Left, see above. |
| 9 | `GCard` has separate paths for a mouse click, a key and a pressed button. The button's own `click.stop` looks redundant but isn't: without it, pressing a nested card would also press the outer one. | Left, see above. |
| 10 | The composable depends on a data attribute set by a component. | Left, see above. |
| 11 | Repeated `ActivityItem` branches. | Left, see above. |
| 12 | Repeated label content in `ToolPanelLabel`. | Left, see above. |
| 13 | Another debounced search input. | Left, see above. |
| 14 | The same gap fix in two consumers of the panel. | Left, see above. |

`e38d0bbdfb2` only explains why the remote file columns are a function.

Checked and found sound: the wrapper around the collection delete menu (`GDropdown` declares `click` as its own event, so `@click.stop` on it would not stop the native click), the multiselect patch, `hideLabel` on `GTable`, the `data-rendered-html` marker, the form label ids and `resolveClickTarget`.

</details>
