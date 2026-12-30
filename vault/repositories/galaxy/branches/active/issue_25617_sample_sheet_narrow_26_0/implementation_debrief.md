# Implementation debrief

STATUS: READY. Eleven commits on `release_26.0`, head `315ab12a6d1`, pushed. CI for that head was queued.

Revised twice on 2026-12-30, both at John's request: a numbered step's label wraps, and card rows wrap in every wizard. John chose the shared card rule, which settles the open scope decision. Earlier debriefs and screenshots are in `earlier_drafts/2/` and `3/`. The issue's own, smaller proposal is still in [alts/original_scope.md](alts/original_scope.md).

## Worth knowing in review

The card rule changes a common window. At 1280 px with the tool and history panels open, which is the default layout, the upload wizard's five source cards go from one row of 59 px cards, 2,607 px tall, to rows of three and two, 527 px tall. With the tool panel closed nothing moves at 1280 or 1400 px, apart from a few pixels in the workbook cards.

## What it does

In an 800 px window with the history panel open:

- The paste box is as wide as its step, and table columns stop shrinking at 125 px and scroll sideways. The column limit applies to all four grids that fit their columns.
- Numbered steps wrap, in all seven wizards. New in this revision: a label wraps too when its step is wider than the wizard, as it is around 1000 px with the tool and history panels both open.
- The sample sheet wizard's source cards, workbook cards and table options fit and are readable.
- Card rows in every wizard wrap when their cards would be narrower than 110 px. The rule is in `GenericWizard.vue` and replaces the one in `UploadSampleSheet.vue`, which is back to its 26.0 version. The zip import wizard uses other cards and isn't covered.

At every width, the paste box fills its step and gets the border it was meant to have. A collection name shown without the type and reference menus is at most 400 px wide.

The wizard's step numbers, next, back and submit now share one list of the steps that apply, instead of each working out which to skip. Unit tests for that pass before and after the change.

## Limit at 800 px

With both side panels open at 800 px the center column is 111 px wide, and the padding around the numbered steps uses all of it. The steps stick out less than before but don't fit. The workflow header and Run button are cut off there too, so this needs a page layout change, not a wizard one.

## Card widths, measured in Galaxy

In px, on Playwright; `/` separates cards in a row, `+` separates rows. "Tools" means the tool panel is open as well as the history.

| Cards | Window | Without the rule | With it |
| --- | --- | --- | --- |
| Upload, 5 sources | 800 | 23 each, 3,545 tall | stacked, 235 each |
| | 1000 | 63 each | 125/125/125 + 203/203 |
| | 1280, tools | 59 each, 2,607 tall | 118/118/118 + 193/193 |
| | 1280 | 119 each | same |
| | 1400, tools | 83 each | 111/111/111/111 + 535 |
| | 1400 | 143 each | same |
| Upload, 3 workbook | 800 | 54/54/68 | stacked, 235 each |
| | 1280 | 214/214/228 | 218 each |
| List, 3 builders | 800 | 68 each | 118/118 + 265 |
| | 1280, tools or not | 128 or 228 each | same |
| History export, 2 formats | 800 and 1280 | 173 and 358 each | same |

## Checks at `315ab12a6d1`

- `test_sample_sheet_wizard.py`: 4 passed on Playwright, 4 on Selenium. The new `test_upload_wizard_cards_narrow_window` fails on Playwright without the rule (cards squeezed to 23 px); that wasn't tried on Selenium.
- eslint, prettier, black, isort and ruff on the changed files pass. mypy passes on the test.
- At `5ec731861ff`: 153 client unit tests, the client type check and `make format`. Not rerun locally, but client unit tests and linting passed in CI at `29241de4bf3`.
- CI on the fork at `29241de4bf3`: 9 workflows passed, including Playwright and Selenium. "Test Galaxy packages" failed on a dropped network connection in `test_export_invocation_to_ro_crate_archive`. macOS startup was cancelled after 40 to 50 minutes; it has failed or been cancelled in every recent run on the fork, on any branch, and passes upstream.

## Reviews of the revisions

[Card rule](subagents/normal_review_card_rule.md): no defect in the rule; three mistakes in the new test, all fixed.

[Step labels](subagents/normal_review_revision.md): no blocking defects. It also covered the navigation cleanup and the workbook card rule, which hadn't been reviewed.

It calculated from the CSS that two things still stick out at 980 px with both panels open: the workbook cards and the type and reference menus (a few pixels). The shared rule lets a card alone on its row shrink, which should fix the cards; that wasn't measured. The menus are unchanged, and were worse before the branch.

## Hardening, second round

Run at `5ec731861ff`; not repeated for the revisions.

The first round is in `earlier_drafts/1/`.

| Step | Result |
| --- | --- |
| [Review after the re-scope](subagents/normal_review_rescope.md) | Four findings, all fixed |
| [Test challenge](test_challenges_debrief.md), [E2E polish](polish_e2e_tests_debrief.md) | Stricter option and back-navigation checks, one more screenshot |
| [Codex](codex_review.md) | Six findings; the squeezed workbook cards were fixed |
| [Maintainability review](thermo_nuclear_review.md) | Navigation cleanup done; three left, with reasons |
| [Scope evaluation](scope_evaluation.md) | Add the shared card rule; done |
| [Screenshots](screenshot_debrief.md) | Ten, retaken for the card rule |
| Refactor baseline | Not run. The refactors already come before the changes that need them |
| Performance | Doesn't apply |

## Not checked

- Cards in the two workflow export wizards, and the history export wizard's destinations with more than one card. The reviewer expects four destinations to become three and one at 1280 px with both panels open.
- The other six wizards' numbered steps in Galaxy with both panels open. Their labels were only tried in the sample sheet wizard, in the trial.
- The upload wizard's paste box, `DisplayCollectionAsSheet` and `FetchGrid` in a browser.
- The sample sheet wizard's auto-pairing step, which only paired sheets show.

## Left alone

The history export wizard's two format cards stick out of their step by about 55 px a side at 800 px, with or without the rule, probably because of the RO-Crate logo's size. They are readable and stay inside the wizard's border.

## Merging forward

26.1 conflicts in `PairedOrUnpairedListCollectionCreator.vue` and `GenericWizard.vue`. `dev` also conflicts in `SampleSheetWizard.vue`, `DisplayCollectionAsSheet.vue`, `SampleSheetGrid.vue`, `FetchGrid.vue` and `useAgGrid.ts`. For `dev`:

- `SampleSheetWizard.vue`: add `w-100` to `dev`'s paste step wrapper, or the paste box shrinks.
- `useAgGrid.ts`: keep `dev`'s version and add `READABLE_COLUMN_MIN_WIDTH`. `PairedOrUnpairedListCollectionCreator.test.ts` mocks that module and needs the constant too.
- `FetchGrid.vue`: use the constant in place of `minWidth: 100`.
- `GenericWizard.vue`: take this branch's navigation. `dev`'s `aria-label` becomes `` `${position + 1}: ${step.label}` ``.
- `test_custom_tools.py` can use the new `set_window_size` to resize its window.

## Snapshot

```
created .../differential-review/snapshots/20261230T200450Z-revision-315ab12a6d18.json
  revision @ 315ab12a6d18 vs origin/release_26.0 (merge-base b602df5b5dcb)
  since 20261230T183504Z-revision-29241de4bf33:
    commits: 10 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   40 carried, 2 changed, 2 new, 1 dropped
    new     315ab12a6d18 Wrap the card rows in every wizard when the cards get too narrow
```
