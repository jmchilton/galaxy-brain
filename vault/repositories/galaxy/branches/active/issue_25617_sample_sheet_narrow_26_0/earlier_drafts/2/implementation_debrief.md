# Implementation debrief

STATUS: BLOCKED on a scope decision. The branch works and is sound as it is: nine commits on `release_26.0`, head `5ec731861ff`, pushed.

## Decide

Should card rows wrap in every wizard, not just the sample sheet one?

The branch makes the sample sheet wizard's three workbook cards wrap in a narrow window. The upload wizard has the same three cards, and four or five source cards, which are still squeezed at 800 px (22 px each for five, in a mock-up). The [second scope evaluation](scope_evaluation.md) recommends one shared rule in `GenericWizard.vue` with a 110 px minimum, replacing the 160 px rule in `UploadSampleSheet.vue`. The first re-scope is used up, so this one is yours.

- **Ship as is:** nothing more to do but CI.
- **Add the rule:** about the same amount of code. In the mock-up nothing moves at 1280 px, but around 1000 px four cards become three and one, and five become three and two. It needs a look in Galaxy at the upload wizard's source and workbook steps (800 and 1280 px) and at the list and history export wizards' cards (1280 px).
- **Go back to the issue's own proposal:** [alts/original_scope.md](alts/original_scope.md). The steps, source cards and menus next to it would stay cut off or overlapping.

## What it does

In an 800 px window with the history panel open:

- The paste box is as wide as its step, and table columns stop shrinking at 125 px and scroll sideways. The column limit applies to all four grids that fit their columns.
- Numbered steps wrap, in all seven wizards.
- The sample sheet wizard's source cards, workbook cards and table options fit and are readable.

At every width, the paste box fills its step and gets the border it was meant to have. A collection name shown without the type and reference menus is at most 400 px wide.

The wizard's step numbers, next, back and submit now share one list of the steps that apply, instead of each working out which to skip. Unit tests for that pass before and after the change.

## Checks at `5ec731861ff`

- `test_sample_sheet_wizard.py`: 2 passed on Playwright, 2 on Selenium. With 26.0's client code the baseline test passes and the narrow one fails.
- Client unit tests for the wizards, grids and exports: 153 passed. Type check, eslint, prettier, `make format` and mypy are clean.
- CI is running on the fork and hasn't been looked at.

## Hardening, second round

The first round is in `earlier_drafts/1/`.

| Step | Result |
| --- | --- |
| [Review after the re-scope](subagents/normal_review_rescope.md) | Four findings, all fixed |
| [Test challenge](test_challenges_debrief.md), [E2E polish](polish_e2e_tests_debrief.md) | Stricter option and back-navigation checks, one more screenshot |
| [Codex](codex_review.md) | Six findings; the squeezed workbook cards were fixed |
| [Maintainability review](thermo_nuclear_review.md) | Navigation cleanup done; three left, with reasons |
| [Scope evaluation](scope_evaluation.md) | Add the shared card rule; see above |
| [Screenshots](screenshot_debrief.md) | Five from the narrow test |
| Refactor baseline | Not run. The refactors already come before the changes that need them |
| Performance | Doesn't apply |

If the rule is added, the reviews of the paste box, grids, steps and navigation still hold. The narrow test already covers the sample sheet's cards, but needs a run on both backends, and the change needs a review and the screenshots above.

## Not checked

- The wizard navigation cleanup and the workbook card rule came out of reviews and haven't been reviewed themselves.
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
created .../differential-review/snapshots/20261229T220308Z-hardening-5ec731861ff4.json
  hardening @ 5ec731861ff4 vs origin/release_26.0 (merge-base b602df5b5dcb)
  since 20261229T203456Z-implementation-5c93e0476f53:
    commits: 0 same, 0 rebased, 1 changed, 8 new, 1 dropped
    hunks:   7 carried, 2 changed, 33 new, 3 dropped
    new     d32046e2e1a6 Baseline tests for the layout of the pasted sample sheet form
    new     a30df802171d Baseline tests for navigating a wizard with skipped steps
    new     44b5ec994db4 Add set_window_size to the browser drivers
    changed dcd21bc7c200 Make fitting columns to the grid the default in useAgGrid (1 differing hunk)
    new     921680934bf1 Keep the pasted sample sheet form readable in narrow windows
    new     0959f16fa481 fix(client): compile SCSS in collection wizard style blocks
    new     e8dcf0f6f4f3 Derive a wizard's navigation from the steps that apply
    new     510a8c20b2bd Wrap a wizard's numbered steps when they don't fit on one row
    new     5ec731861ff4 Fit the sample sheet wizard's cards and options in narrow windows
```
