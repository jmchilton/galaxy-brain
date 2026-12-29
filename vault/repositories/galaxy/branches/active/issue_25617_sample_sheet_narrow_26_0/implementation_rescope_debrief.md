# Re-scope debrief

The scope evaluation recommended a modest expansion, and I followed it: every step of the sample sheet wizard now fits an 800 px window with the history panel open, not just the paste box and the table. The original scope is kept in [alts/original_scope.md](alts/original_scope.md).

## Added

| Problem at 800 px (the wizard step runs from 163 to 426) | Before | After |
| --- | --- | --- |
| Numbered steps, `GenericWizard.vue` | ran to 559 | wrap, end at 405 |
| Source cards, `SampleSheetWizard.vue` | 84 to 505, visible from 105 to 484 | one column, 179 to 410 |
| Workbook cards, `UploadSampleSheet.vue` (found later, by Codex) | 52 px wide, 1,789 px tall | stacked, 231 px wide |
| Type and Reference menus, `SampleSheetGrid.vue` | overlapped by 68 px | each on its own row |

- PR #25498 touches none of these, and they show on desktop, not only on a phone as the issue says.
- The remote folder, dataset and collection steps were measured too, and already fit.
- The SCSS fix for the collection wizards' style blocks is a cherry-pick of 88b9a2a44e8, already on 26.1 and `dev`. The paste box gets its intended border color and corner radius at every width.

## Left out

- Refitting grids when their columns change later: no current screen triggers it, and it would discard widths users have dragged.
- Card decks in the other wizards, and the phone-only keyboard and column handle problems from the issue.

## Review after the re-scope

Run via Opus at high effort. All four findings were fixed:

1. **List wizard steps moved at normal widths.** Its last step is usually skipped but was still in the page, so the last visible step no longer stayed at the right edge. The wizard now renders only the steps that apply.
2. **The source card check would have passed without the column change.** It now also requires cards at least 160 px wide.
3. **A card could split across two columns** in windows of about 422 to 575 px. Added `break-inside: avoid`.
4. **The collection name filled the whole form** when it was the only option shown. It is now centered and at most 400 px wide.
