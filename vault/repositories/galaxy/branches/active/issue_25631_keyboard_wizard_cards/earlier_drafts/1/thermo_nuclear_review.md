# Thermo-nuclear review

Run via Opus 5.6 at high effort.

Simplified `SelectableCard.vue`: two computed values are gone, with no change in behavior. The other comments were not acted on. The largest of them, that table rows need a shared fix, is in [scope_evaluation.md](scope_evaluation.md).

Not acted on:

- **Name button built by hand in `SelectionList.vue`:** the real fix belongs in `GTable`, which is a scope change.
- **Six near-identical `SourceFrom*.vue` files:** already so on `dev`, and their texts and conditions differ. Merging them is a separate cleanup.
- **Hover borders defined in four places:** merging them changes how some cards look, which needs a browser check.
- **Overlay button repeated from `GCard`:** sharing it means changing `GCard`, which has 1,271 lines and many users, to save about ten lines of CSS.

<details>
<summary>Full review</summary>

**Verdict:** the structure is right. One card component replaces the hand-built cards in 14 components, and no file crosses 1,000 lines. One component was more complicated than it needed to be.

## Acted on

**1. `SelectableCard.vue`: `headerProps` was a needless layer.** It built an object of three header props, or an empty one, and spread it on `BCard`. `BCard` only renders a header when `header` is set, so the two color props can be passed always and only `header` depends on `titleInHeader`.

**2. `SelectableCard.vue`: `ariaPressed` was a nested ternary with an inaccurate comment.** It is now `selected?.toString()` in the template. The comment said Vue's compat build drops an attribute that is false, but Galaxy turns that off for its own components. It still happens here because the button is rendered inside a `BCard`, a Vue 2 component. Passing the plain boolean was tried: the unselected cards lost `aria-pressed` and `ExportFormatSelector.test.ts` failed. The comment now gives the right reason.

## Not acted on

**3. `SelectionList.vue`: the label cell chooses between a folder button, an item button and plain text**, using a dynamic `<component>` with a conditional `type`. It is the most awkward markup in the branch. The cause is that `GTable` offers clickable rows with no control for the keyboard, so each table has to make its own. Rearranging this cell would only move the conditions around.

**4. `SourceFrom*.vue`: six files that differ in a title, a key and a sentence.** The branch makes this more visible, as each is now only a `SelectableCard`. A list of sources rendered in one loop could replace them, but two wizards show different subsets under different conditions, and two files share the key `collection`.

**5. Hover styles:** `GenericWizard`, `HistoryExportWizard`, `ExportFormatSelector` and `CollectionTypeCards` each set a hover border, in different colors. `SelectableCard` is the natural owner. `GenericWizard`'s rule must stay for the `GCard`s in `ZipSelector`.

**6. The overlay button repeats `GCard`'s `.g-card-click-target`.** Two small copies are acceptable. A third would justify a shared piece.

## Checked, no comment

- `selected` has three states (chosen, not chosen, not a choice). That is documented on the prop and used by the two cards that only open a dialog.
- `titleClass` and `titleInHeader` each have real callers.
- `isClickable` and `composedPartialPath` are reused from `utils/dom.ts`, as in the workflow editor's `Node.vue`.
- Deleting `Common/Wizard/utils.ts` leaves nothing behind.
- `tab_to` is identical on the three branches.

## Checks after the edit

vitest for `Common`, `Collections`, `SelectionDialog` and both export wizards: 73 files, 511 tests passed. `vue-tsc`, eslint and prettier are clean. An earlier run had one timeout in `VegaWrapper.test.ts`, which this branch doesn't touch; it passed in later runs. No browser test was run.

</details>
