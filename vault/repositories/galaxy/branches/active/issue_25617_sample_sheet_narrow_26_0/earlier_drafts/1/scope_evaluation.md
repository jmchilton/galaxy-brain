Run via Opus 5.6 at high effort.

**Expand modestly.** Three more parts of the same wizard break in the same 800 px desktop window, and PR #25498 touches none of them. Let the numbered steps wrap (`GenericWizard.vue`), let the Type / Reference / Collection Name fields wrap (`SampleSheetGrid.vue`), and cherry-pick the merged SCSS fix that 26.0 never got. Also fix the source cards on the first step if a screenshot confirms they are cut off. Leave out refitting columns that change after the grid is ready: no screen can trigger it today. This adds roughly 40 lines of client code and 25 of test.

| Item | Verdict | Main reason |
| --- | --- | --- |
| Numbered steps run off the right edge | Add | At 800 px the current step's label is cut off. #25498 doesn't touch the wizard, and its styles stop at 768 px. |
| Type / Reference / Collection Name overlap | Add | Not phone only: the fields overlap at 800 px, on the step this branch fixes. #25498 doesn't touch it. |
| `PasteData.vue` lacks `lang="scss"` | Add, by cherry-pick | Already merged to `dev` (#23208) and 26.1 (#23217). The 26.1 commit applies cleanly here. |
| Source cards on the first step | Add if confirmed | A mock-up shows them about 90 px wider than the step on each side, for the same reason as the paste box. Not seen in Galaxy. |
| Columns that change after the grid is ready | Leave out | Nothing changes them today. |
| Card rows in the other wizards | Leave out | The same fix would change how they look at normal widths. |
| Keyboard on first tap, 8 px column handle | Leave out | Touch behavior, not layout. |

## Possible Decompositions

The branch adds 109 lines, 80 of them test code or selectors. As implemented, it could land as:

1. **Baseline test** (33bd3d4c171): the layout test at the default window size, its helpers and one selector.
2. **`useAgGrid` default** (35b0da82572): four copies of the fitting function become the default. No behavior change.
3. **The fix** (d67136f2a5a): paste box width, 125 px column floor, 800 px test. Needs 1 for the test helpers and 2 for the floor.

The paste box and the column floor are independent and could be separate too. Of the additions, the cherry-pick and the wizard steps stand alone; the fields and source cards belong with the fix.

## Scope: as implemented

The paste box is as wide as its step, and fitted columns stop shrinking at 125 px in the four grids that use the default.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes both numbered problems in the issue.</li><li>Reviewed, with tests at two widths.</li></ul> | <ul><li>At 800 px, the branch's own screenshots still show the third step cut off on both screens.</li><li>The fields under the fixed table still overlap at 800 px.</li><li>Leaves both to #25498, which doesn't cover them.</li></ul> |

## Scope: numbered steps wrap (recommended)

Lay the steps out as a wrapping row instead of a one-row grid. This covers all seven wizards built on `GenericWizard.vue`.

| Pros | Cons |
| --- | --- |
| <ul><li>Shows which step you are on at any width.</li><li>Removes code: `stepsGridColumnsTemplate`, which its comment calls a workaround, is no longer needed.</li><li>In a mock-up, step positions are unchanged wherever they fit on one row today.</li></ul> | <ul><li>Affects the history export, invocation export, export on completion, zip import and list wizards too.</li><li>In very narrow panels the steps take two or more rows.</li></ul> |

**Change**

- `.wizard-steps`: `display: flex; flex-wrap: wrap; row-gap: 0.5rem`, replacing the three grid properties.
- `.wizard-step`: `flex: 1 1 auto`. Last child: `flex: 0 0 auto`, replacing `justify-self: end`.
- `.step-line.fill`: `width: calc(100% - 5px)`, so its 5 px margin doesn't push it past the end of a wrapped row.
- Delete `stepsGridColumnsTemplate`.

**Check**

- In the 800 px test, assert on both steps that every `.wizard-step:not(.skipped)` lies inside `.wizard .step-content` horizontally. This should fail without the change.
- Compare screenshots at 1280 px before and after for the sample sheet wizard and one export wizard.

<details><summary>Measurements</summary>

Mock-up in Chromium: the wizard's CSS and labels with Bootstrap's stylesheet and the system font, so widths are a few pixels off Galaxy's. The card around the steps adds about 52 px of padding.

| Wizard path | Width the steps need |
| --- | --- |
| Sample sheet, pasted table | 375 |
| Sample sheet with auto pairing | 508 |
| Build file set, pasted table | 607 |
| Zip import | 619 |
| History export, remote source | 636 |
| Build file set, workbook | 833 |

The sample sheet's step is 263 px wide in an 800 px window, 463 at 1000 and 743 at 1280. So sample sheets with auto pairing would run over at 1000 px as well. The other wizards sit in other panels, whose widths weren't measured.

</details>

## Scope: the fields under the table wrap (recommended)

Each field gets a minimum width and moves to the next line when it doesn't fit.

| Pros | Cons |
| --- | --- |
| <ul><li>At 800 px the Type and Reference menus overlap by about 68 px, and the collection name box is about 52 px wide.</li><li>Same step and same cause as the table: a fixed layout that ignores the panel's width.</li></ul> | <ul><li>`SampleSheetGrid.vue` already conflicts when merging forward. 26.2 and `dev` use other conditions and a different input component there, so the new layout must be applied by hand.</li></ul> |

**Change**

- Replace the `BRow` and its three `BCol cols="4"` with one `d-flex flex-wrap` container with a gap. Fields: `flex: 1 1 170px`; the collection name: `flex: 1 1 230px`.
- Bootstrap's responsive columns (`cols="12" md="4"`) won't do: they follow the window's width, and an 800 px window already counts as `md`.

**Check**

- In the 800 px test, assert that the three fields' rectangles don't overlap and that they stay inside the step.
- Compare a screenshot at 1280 px, where the three should stay on one row. They do in the mock-up.

<details><summary>Why they overlap</summary>

`UploadSelect.vue` fixes its menu at 150 px, but a third of the row is about 87 px at 800 px, padding included. In the mock-up the menus just touch at 1000 px and are clear at 1280 px.

</details>

## Scope: compile the wizard's SCSS (recommended)

Cherry-pick 88b9a2a44e8, the 26.1 backport (#23217), with `-x`, as its own commit. It adds `lang="scss"` to `PasteData.vue`, `CardUploadWorkbook.vue` and `SampleSheetWizard.vue`.

| Pros | Cons |
| --- | --- |
| <ul><li>Browsers discard the paste box's border color, corner radius and font size today, because the variables are never compiled.</li><li>Three lines, already reviewed, and brings these files closer to 26.1.</li></ul> | <ul><li>Changes the paste box's look at every width, to what 26.1 and later show.</li><li>Not a narrow window problem, so the PR needs a line about it.</li></ul> |

**Check**: the client builds without the `blue.scss is empty` warning, and a screenshot of the paste step shows the light border.

## Scope: source cards fit the first step (recommended if confirmed)

"Select source" lays its cards out in three columns whatever the panel's width, so they can stick out on both sides like the paste box did.

| Pros | Cons |
| --- | --- |
| <ul><li>First step of the path in the issue, same cause.</li><li>Two small changes in `SampleSheetWizard.vue`, the only place that uses this card layout.</li></ul> | <ul><li>Only seen in a mock-up. By its numbers, about 16 px would be cut off on each side at 800 px.</li></ul> |

**Change**: give the step's wrapper `w-100`, and its `.card-columns` `columns: 3 160px`, meaning up to three columns of at least 160 px. In the mock-up that gives one column at 800 px, two at 1000 and the same three at 1280.

**Check**: take a screenshot of the first step at 800 px before changing anything, and drop this item if no card is cut off. Otherwise assert in the 800 px test that the cards stay inside the step.

## Scope: refit columns that change later (not recommended)

`useAgGrid` could refit whenever the grid gets new columns, for example on AG Grid's `newColumnsLoaded` event.

| Pros | Cons |
| --- | --- |
| <ul><li>One place would cover every grid that uses the default.</li></ul> | <ul><li>No current screen changes columns after the grid is ready, so it couldn't be tested through the UI.</li><li>Would discard column widths the user has dragged.</li></ul> |

<details><summary>Why nothing triggers it</summary>

- `DisplayCollectionAsSheet` is only shown through its route, and `Analysis.vue` keys the router view by `$route.fullPath`, so another collection gets a new grid. Within one, the grid is only created once the collection has loaded.
- `FetchGrid`'s watcher has a getter that returns nothing (`() => { props.target; }`), so it runs once and never again. If `target` did change, the rows would be stale too, a larger problem than column widths. `SampleSheetGrid` on 26.0 has the same kind of watcher; `dev` no longer does.

</details>

## Scope: the other wizards' cards and the phone items (not recommended)

Nine other components show wizard cards in a `BCardGroup deck`, which squeezes them instead of wrapping. The issue also lists two touch problems.

| Pros | Cons |
| --- | --- |
| <ul><li>In the mock-up, five cards in a deck shrink to 22 px each in a panel as narrow as the sample sheet's.</li></ul> | <ul><li>A minimum card width would change ordinary windows too: five cards at 1280 px become rows of three and two.</li><li>Those wizards sit in wider panels, and none was checked in a browser.</li><li>The keyboard and column handle problems are about touch, not width.</li></ul> |

The card decks would suit a separate issue.

## What #25498 covers

Checked on 2026-12-29 at 1ba3d60718f. It is open against `dev`, so it wouldn't fix 26.0 either way. Its diff has no change to `GenericWizard.vue`, `SampleSheetGrid.vue`, `PasteData.vue`, `useAgGrid.ts` or `UploadSelect.vue`, and doesn't mention the wizard's classes. In the run form it restyles only the page around the wizard, below 768 px. Nothing recommended here duplicates it or edits a file it changes.
