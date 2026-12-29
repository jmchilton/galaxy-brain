Run via Opus 5.6 (claude-opus-5-6) at high effort.

**Expand, by one CSS rule.** Move the workbook cards' wrapping rule from `UploadSampleSheet.vue` into `GenericWizard.vue`, so it covers the card rows in every wizard, with a 110 px basis instead of 160 px. Today the branch fixes the sample sheet's three workbook cards but not the same three in the upload wizard's `UploadFetchWorkbook.vue`, nor that wizard's four or five source cards. The first evaluation left these out because a minimum card width would rearrange ordinary windows. At 110 px it doesn't: in a mock-up the cards stack at 800 px and stay on one row at 1280 px and up. It is about as much code as the branch has now. Everything else is the right size for `release_26.0`, and the branch is also sound without this change.

| Item | Verdict | Main reason |
| --- | --- | --- |
| Everything on the branch now | Keep | Every wizard step on the issue's path fits at 800 px, and shared causes are fixed in shared code. |
| Card rows in the other wizards | Add | Same cards, same cause, and one shared rule replaces a one-off. |
| Wizard navigation cleanup | Keep | The wrapping steps need the list of steps that apply; one list replaces four versions of the skip logic. |
| Refit grids when a side panel or the columns change | Leave out | Discards widths the user dragged; the table stays readable without it. |
| Both side panels open at 800 px | Leave out | About 100 px is left for the page, and nothing on it fits. |
| A step's `width`, leftover flex rule in `PasteData` | Leave out | Nothing a user can see. |
| Keyboard on first tap, 8 px column handle | Leave out | Touch behavior, not layout. |

## Possible Decompositions

The branch adds 360 lines and removes 143. Client code, without tests and selectors, is 108 added and 143 removed. The current commits already follow these lines.

**By topic, four PRs**

1. **SCSS fix** (bd7b92a56b0): the cherry-pick from 26.1. Stands alone.
2. **Wizard steps** (2d1a1fa9bae, dc3e3a1a743, 2b8d6b62360): navigation unit tests, one list of steps that apply, wrapping steps. The browser assertion for wrapping needs the test file from 3; the rest stands alone. The shared card rule would fit here.
3. **Paste box and grids** (e766b9ddcc6, c19dd86792e, daeeed4522a, dce6368463b): baseline browser test, `set_window_size`, the `useAgGrid` default, then the fix for the two numbered problems in the issue.
4. **Cards and options** (cd2c5911d21): needs the test helpers from 3.

Order: 1, 3, 2, 4.

**By risk, two PRs**

1. Preparation without intended layout changes: both baseline test commits, `set_window_size`, the `useAgGrid` default and the navigation cleanup.
2. The visible changes: SCSS, paste box and column floor, wrapping steps, cards and options.

## Scope: as implemented

Every step of the sample sheet wizard fits an 800 px window with the history panel open. Fitted columns keep at least 125 px in four grids, and numbered steps wrap in all seven wizards.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes both numbered problems in the issue and the ones next to them on the same path.</li><li>The column floor and wrapping steps are in shared code, so other grids and wizards gain too.</li><li>Browser tests at two widths and unit tests for the navigation.</li></ul> | <ul><li>The workbook card fix is scoped to one component, though its twin has the same cards.</li><li>`BuildFileSetWizard.vue` gets a fixed paste box and wrapping steps, but its source cards stay squeezed.</li><li>Conflicts with `dev` in seven client files.</li></ul> |

## Scope: card rows in every wizard (recommended)

One rule in `GenericWizard.vue` lets any `BCardGroup deck` inside a wizard wrap when its cards would get narrower than 110 px.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the upload wizard's workbook and source cards, and covers the list wizard's builder cards and the export wizards' format and destination cards.</li><li>Replaces the scoped rule in `UploadSampleSheet.vue`, so the code barely grows.</li><li>In the mock-up, two to five cards keep today's widths at 1280 and 1400 px.</li><li>Card rows added to a wizard later are covered too.</li></ul> | <ul><li>Changes windows around 1000 px: four cards become three and one, five become three and two.</li><li>Measured only in a mock-up. The other wizards need a look in Galaxy.</li><li>At 1000 px the sample sheet's workbook cards go back to one row of 124 px cards, as before the branch.</li></ul> |

**Change**

- In `GenericWizard.vue`, under `.wizard`: `.card-deck { row-gap: 1rem; }` and `.card-deck > .card { flex-basis: 110px; }`.
- Delete the style block in `UploadSampleSheet.vue`.

**Check**

- The existing 800 px test covers the sample sheet's workbook cards, which stack at about 230 px wide.
- Screenshot the upload wizard's source and workbook steps at 800 and 1280 px, and the list and history export wizards' card steps at 1280 px, where nothing should move.

<details><summary>Measurements</summary>

Standalone Chromium page with Bootstrap's stylesheet and approximate card text, not Galaxy. Step widths are the sample sheet wizard's: 263, 463, 743 and 863 px for windows of 800, 1000, 1280 and 1400. The upload wizard (`/rules`) sits in the same center column, but its own step width wasn't measured. Steps 30 px narrower gave the same rows at 800 and 1280.

Card widths in px; `/` separates cards in a row, `+` separates rows.

| Cards | Window | Today | 110 px basis | 160 px basis |
| --- | --- | --- | --- | --- |
| 5 source cards | 800 | 22 each, 1,823 tall | stacked, 231 each, 821 tall | stacked, 231 each |
| | 1000 | 62 each | 124/124/124 + 201/201 | 201/201 + 201/201 + 431 |
| | 1280 | 118 each | 118 each | 217/217/217 + 341/341 |
| | 1400 | 142 each | 142 each | 185/185/185/185 + 831 |
| 4 source cards | 800 | 35 each | stacked, 231 each | stacked, 231 each |
| | 1280 | 155 each | 155 each | 217/217/217 + 711 |
| 3 workbook cards | 800 | 57 each, 1,338 tall | stacked, 231 each, 493 tall | stacked, 231 each |
| | 1000 | 124 each | 124 each | 201/201 + 431 |
| | 1280 | 217 each | 217 each | 217 each |
| 2 "what to create" cards | 800 | 101 each | stacked, 231 each | stacked, 231 each |
| | 1280 | 341 each | 341 each | 341 each |

The 160 px column is why the first evaluation held back. Bootstrap gives each card 30 px of side margins, so five cards at 110 px need 700 px, and the row has about 757 px at 1280.

</details>

## Scope: the workbook cards' twin only

Share the current 160 px rule between `UploadSampleSheet.vue` and `UploadFetchWorkbook.vue`, and leave other card rows alone.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest expansion, with nothing to check at normal widths: three cards stay on one row at 1280 px.</li></ul> | <ul><li>The upload wizard's source cards stay at 22 to 35 px on the step before.</li><li>Needs a shared file or a second copy for a rule `GenericWizard.vue` can hold.</li></ul> |

## Scope: drop the navigation cleanup

Contract by leaving out dc3e3a1a743 and its unit tests, and wrap the steps with CSS alone.

| Pros | Cons |
| --- | --- |
| <ul><li>Leaves next, back and submit untouched in seven wizards on a release branch.</li><li>One less conflict to think about when merging forward.</li></ul> | <ul><li>Skipped steps would stay in the page, which put the list wizard's last step in the wrong place in an earlier draft.</li><li>Brings back four versions of the skip logic, about 55 lines.</li><li>The behavior is pinned by tests that pass before and after.</li><li>`GenericWizard.vue` conflicts with `dev` either way.</li></ul> |

## Scope: the original scope

Contract to [alts/original_scope.md](alts/original_scope.md): the paste box and the column floor.

| Pros | Cons |
| --- | --- |
| <ul><li>Exactly what the issue proposes, and the smallest change for a release.</li></ul> | <ul><li>A user in the issue's own 800 px window would still meet cut-off steps, cut-off source cards and overlapping menus.</li><li>Those show on desktop, so #25498's phone layout wouldn't fix them.</li></ul> |

## Scope: refit grids after they open

Refit columns when the grid's width or its columns change. Raised by Codex and by the first normal review.

| Pros | Cons |
| --- | --- |
| <ul><li>Closing the history panel would no longer leave unused space beside the table.</li></ul> | <ul><li>Discards widths the user dragged, unless those are tracked.</li><li>Same as before this branch, and cosmetic: columns stay readable and the grid scrolls.</li><li>No current screen changes a grid's columns after it opens.</li></ul> |

## Scope: small leftovers and phone items

A step's `width` setting that does nothing, the leftover flex rule in `PasteData.vue`, both side panels open at 800 px, and the issue's two touch problems.

| Pros | Cons |
| --- | --- |
| <ul><li>Would clear the remaining review notes and the issue's list.</li></ul> | <ul><li>The first two are cleanup with no visible gain, better done on `dev`.</li><li>With both panels open there is no room for any layout.</li><li>The touch problems need changes to how the grid is edited, and 26.0 has no phone layout.</li></ul> |

## Merging forward

A trial merge with `dev` conflicts in seven client files: `PairedOrUnpairedListCollectionCreator.vue`, `SampleSheetWizard.vue`, `DisplayCollectionAsSheet.vue`, `SampleSheetGrid.vue`, `GenericWizard.vue`, `FetchGrid.vue` and `useAgGrid.ts`. With 26.1 it is only the first and `GenericWizard.vue`. The recommended rule adds no new file to that list. `dev` still has plain card decks in the wizards, so the rule applies there too.
