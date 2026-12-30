# Initial implementation debrief

Keyboard users can now pick the cards in the import, sample sheet and export wizards, and an item in the collection dialog.

## What changed

- New `client/src/components/Common/SelectableCard.vue`: a card with a real button behind its content. Links in a card stay outside the button, so no control is nested in another. It replaces the clickable `BCard`s in the import and sample sheet wizards, the collection type and builder pickers, `ExportFormatSelector`, and the history and invocation export wizards. `Common/Wizard/utils.ts` (`borderVariant`) had no other users, so it's gone.
- `SelectionList.vue`: the name of an item to pick is a button, as folders already were. Rows with checkboxes keep plain names.
- `tab_to` moved from the workflow editor tests to the shared Selenium mixin. The two sibling branches make the same move, so whichever merges later has a trivial conflict.

## Behavior to know about

- Clicking a link inside a card no longer also selects the card.
- `CollectionTypeCards.test.ts` pressed Enter and Space on the card itself. The card no longer takes focus, so those checks now click the card and its button; the real key presses are covered by the browser test.
- `WhichBuilder.test.ts` finds "Advanced Options" by its text, because the cards now contain buttons too.

## Tests

- Baseline tests for the cards are the first commit and pass on `dev`.
- vitest for the touched areas: 74 files, 535 tests passed. `vue-tsc` is clean.
- New browser test `test_sample_sheet_from_existing_collection_with_keyboard` passes on Playwright and Selenium. It wasn't run against the old client; the unit tests for the dialog were red first.

## Not covered here

Other clickable tables have rows that can't be reached by keyboard, seen by reading the code: data library upload (libraries and folders), remote files upload (folders), `TrsSearch`, `JobStepJobs`, `ContainerIndex`, `ResolutionIndex` and `JobsTable`. The issue doesn't list them.

## Snapshot

```
created …/issue_25631_keyboard_wizard_cards/differential-review/snapshots/20261230T230110Z-implementation-bfebc7f93f04.json
  implementation @ bfebc7f93f04 vs origin/dev (merge-base e5a2d71a4f28)
  first snapshot: 4 commits, 27 files, 56 hunks
```
