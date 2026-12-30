# Implementation debrief

STATUS: BLOCKED on a scope decision. The branch works and is sound as it is: ten commits on `release_26.0`, head `29241de4bf3`, pushed.

Revised on 2026-12-30: John asked for the numbered steps' overflow to be fixed. The previous debrief and screenshots are in `earlier_drafts/2/`.

## Decide

Should card rows wrap in every wizard, not just the sample sheet one?

The branch makes the sample sheet wizard's three workbook cards wrap in a narrow window. The upload wizard has the same three cards, and four or five source cards, which are still squeezed at 800 px (22 px each for five, in a mock-up). The [second scope evaluation](scope_evaluation.md) recommends one shared rule in `GenericWizard.vue` with a 110 px minimum, replacing the 160 px rule in `UploadSampleSheet.vue`. The first re-scope is used up, so this one is yours.

- **Ship as is:** nothing more to do but CI.
- **Add the rule:** about the same amount of code. In the mock-up nothing moves at 1280 px, but around 1000 px four cards become three and one, and five become three and two. It needs a look in Galaxy at the upload wizard's source and workbook steps (800 and 1280 px) and at the list and history export wizards' cards (1280 px).
- **Go back to the issue's own proposal:** [alts/original_scope.md](alts/original_scope.md). The steps, source cards and menus next to it would stay cut off or overlapping.

## What it does

In an 800 px window with the history panel open:

- The paste box is as wide as its step, and table columns stop shrinking at 125 px and scroll sideways. The column limit applies to all four grids that fit their columns.
- Numbered steps wrap, in all seven wizards. New in this revision: a label wraps too when its step is wider than the wizard, as it is around 1000 px with the tool and history panels both open.
- The sample sheet wizard's source cards, workbook cards and table options fit and are readable.

At every width, the paste box fills its step and gets the border it was meant to have. A collection name shown without the type and reference menus is at most 400 px wide.

The wizard's step numbers, next, back and submit now share one list of the steps that apply, instead of each working out which to skip. Unit tests for that pass before and after the change.

## Limit at 800 px

With both side panels open at 800 px the center column is 111 px wide, and the padding around the numbered steps uses all of it. The steps stick out less than before but don't fit. The workflow header and Run button are cut off there too, so this needs a page layout change, not a wizard one.

## Checks at `29241de4bf3`

- `test_sample_sheet_wizard.py`: 3 passed on Playwright, 3 on Selenium. The new `test_steps_fit_between_side_panels` (1010 px) fails in both without this revision's CSS. After its width went from 980 to 1010 px, only that test was rerun on Playwright.
- In a trial of the same CSS, no step moved at 1280 px.
- The five wizard navigation unit tests, eslint and prettier on `GenericWizard.vue`, and black, isort and ruff on the test pass. mypy passed before the width change.
- At `5ec731861ff`, before this revision: 153 client unit tests, the client type check and `make format`. Not rerun.
- CI on the fork: at `5ec731861ff` 23 workflows passed, including Playwright and Selenium; macOS startup is marked failed, because its two startup jobs were cancelled after 40 and 49 minutes; the cause is unknown. CI for `29241de4bf3` was queued.

## Review of this revision

[Review](subagents/normal_review_revision.md): no blocking defects. It also covered the navigation cleanup and the workbook card rule, which hadn't been reviewed.

It calculated from the CSS that two things still stick out at 980 px with both panels open: the workbook cards (at least 8 px a side, from the 160 px minimum) and the type and reference menus (a few pixels). Both were worse before the branch. If the shared card rule is added, let the cards shrink below their minimum when alone on a row.

## Hardening, second round

Run at `5ec731861ff`; not repeated for this revision.

The first round is in `earlier_drafts/1/`.

| Step | Result |
| --- | --- |
| [Review after the re-scope](subagents/normal_review_rescope.md) | Four findings, all fixed |
| [Test challenge](test_challenges_debrief.md), [E2E polish](polish_e2e_tests_debrief.md) | Stricter option and back-navigation checks, one more screenshot |
| [Codex](codex_review.md) | Six findings; the squeezed workbook cards were fixed |
| [Maintainability review](thermo_nuclear_review.md) | Navigation cleanup done; three left, with reasons |
| [Scope evaluation](scope_evaluation.md) | Add the shared card rule; see above |
| [Screenshots](screenshot_debrief.md) | Six, retaken for this revision |
| Refactor baseline | Not run. The refactors already come before the changes that need them |
| Performance | Doesn't apply |

If the rule is added, the reviews of the paste box, grids, steps and navigation still hold. The narrow test already covers the sample sheet's cards, but needs a run on both backends, and the change needs a review and the screenshots above.

## Not checked

- The other six wizards' numbered steps in Galaxy with both panels open. Their labels were only tried in the sample sheet wizard, in the trial.
- The upload wizard's paste box, `DisplayCollectionAsSheet` and `FetchGrid` in a browser.
- The sample sheet wizard's auto-pairing step, which only paired sheets show.

## Merging forward

26.1 conflicts in `PairedOrUnpairedListCollectionCreator.vue` and `GenericWizard.vue`. `dev` also conflicts in `SampleSheetWizard.vue`, `DisplayCollectionAsSheet.vue`, `SampleSheetGrid.vue`, `FetchGrid.vue` and `useAgGrid.ts`. For `dev`:

- `SampleSheetWizard.vue`: add `w-100` to `dev`'s paste step wrapper, or the paste box shrinks.
- `useAgGrid.ts`: keep `dev`'s version and add `READABLE_COLUMN_MIN_WIDTH`. `PairedOrUnpairedListCollectionCreator.test.ts` mocks that module and needs the constant too.
- `FetchGrid.vue`: use the constant in place of `minWidth: 100`.
- `GenericWizard.vue`: take this branch's navigation. `dev`'s `aria-label` becomes `` `${position + 1}: ${step.label}` ``.
- `test_custom_tools.py` can use the new `set_window_size` to resize its window.

## Snapshot

```
created .../differential-review/snapshots/20261230T183504Z-revision-29241de4bf33.json
  revision @ 29241de4bf33 vs origin/release_26.0 (merge-base b602df5b5dcb)
  since 20261229T220308Z-hardening-5ec731861ff4:
    commits: 9 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   38 carried, 4 changed, 1 new, 0 dropped
    new     29241de4bf33 Wrap a wizard step's label when the step is wider than the wizard
```
