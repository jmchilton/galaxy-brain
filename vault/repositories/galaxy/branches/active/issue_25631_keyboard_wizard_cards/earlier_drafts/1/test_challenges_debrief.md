# Test challenges debrief

Run via Opus 5.6 at high effort.

Cut the unit tests that repeated the browser tests or needed the new component to exist, and added a keyboard test for the history export wizard. The new and changed browser tests haven't been run yet.

## Changed

- **`wizardCards.test.ts`**: from 23 cases to 5. Existing browser tests already pick the other source cards and both "what are you creating" cards. Kept what they don't: remote files and an existing collection in the rule-based import, marking what is being created, and reopening the dataset dialog from its card. The `SelectCollection` case and its mock went, because the keyboard browser test reopens that dialog. New: the dialog card isn't announced as a toggle.
- **`SelectableCard.test.ts`**: dropped. Without the branch it could only fail on the missing import. Its checks now run through real users of the card, `ExportFormatSelector.test.ts` and `HistoryExportWizard.test.ts`.
- **`ExportFormatSelector.test.ts`**: a click on any part of a card picks its format once; its button does too; the button has a name, description and pressed state; following "Learn more" doesn't pick the card.
- **`HistoryExportWizard.test.ts`**: new baseline test that only the chosen destination has a filled header.
- **`SelectionDialog.test.js`**: "leaves picking to the checkbox when rows have one" passes on `dev`, so it moved to the baseline commit.
- **New browser test** `test_history_export_wizard_with_keyboard`: the export wizards show the card differently (title in a header, links in the text) and had no keyboard test. It stops at the last step, since other tests cover the export itself.

## Kept as is

- `CollectionTypeCards.test.ts` and `WhichBuilder.test.ts`: edits to tests that were on `dev`, already covered by the review.
- The mock of `getGalaxyInstance` in `wizardCards.test.ts`: `SelectDataset` still opens its dialog through the global Galaxy object, and changing that is a separate refactor.
- No keyboard test for the invocation export wizard. It uses the same card the same way, and reaching it needs a workflow run.

## Red and green

- Baseline tests pass on the unchanged client. That run used a temporary checkout, where one older `HistoryExportWizard` test failed with or without these changes, because of how the checkout was linked. It passes in the real worktree.
- Against the unchanged client, 7 cases fail and no others: the card button (3 files), its name and pressed state, the link, the toggle, and the dialog item button (2 cases). Most fail because there is no button to find, which is the bug.
- The browser tests should fail on `dev` at the first `tab_to` a card. That is reasoned, not run.

## Results

- vitest for the touched areas: 556 of 557 passed (one more case was added after that run, and its area passes). The other, a `VegaWrapper` test this branch doesn't touch, took 8 seconds and failed in the full run; it passes alone.
- `vue-tsc`, eslint, prettier, ruff, black and isort are clean.

## Only one destination in the browser test

A default test server probably offers only "Temporary Direct Download", which is already selected. So the browser test proves that card can be reached by keyboard, not that a key press changes the destination. The format step does prove a change.
