# Initial implementation debrief

This is the state before the reviews, `aa6b703a28e`. What changed since is in [implementation_debrief.md](implementation_debrief.md).

In the workflow extraction form, an input gets a number after its name only if another **checked** input has that name. An input that isn't checked no longer takes a name.

## What the form does now

| Step | Before | Now |
| --- | --- | --- |
| Open the form: ☐ Table (deleted), ☑ Table | The checked one is `Table (2)` | It is `Table` |
| Open it from a notebook that doesn't use the first Table | The used one is `Table (2)` | It is `Table` |
| Uncheck one of two inputs, rename the other to its name | The name gets a number | The name is kept |
| Check an input whose name is taken | It had a number already, or none was needed | It gets a number. No other input changes |
| Uncheck an input | No name changes | No name changes |

## Where it is

- `WorkflowExtractionForm.vue`: `nameInput` names one input against the other checked ones. It is used when an input is checked and when it is renamed. When the form opens, the boxes are now ticked before the names are made.
- `selectedInputSteps`, the list of checked inputs, was part of `selectedInputs`. It has the name and the code it has in draft PR #24225, so that the two merge more easily.
- `types.ts`: an input also keeps `ownName`, its name without a number.

## Differs from the sketch

The sketch made the new number from the name on the card. With three files called Table, checking and unchecking could then give `Table (2) (2)`. The form now always starts from `ownName`. One effect: an input that is unchecked and checked again loses its number if the plain name is free by then.

## Tests

- **Vitest:** 5 new tests, 53 in the file, all pass. One is a baseline test. The other 4 fail without the fix, each at its own assertion. The 7 tests of the prepared issue pass too.
- **Browser, with a real server:** one new test, passed with Playwright. It follows the steps of the issue up to the saved workflow, whose input is called `Table`. This is the check the triage had left open.
- `vue-tsc`, eslint, prettier, ruff and black have nothing to report.

## Snapshot

```
created .../differential-review/snapshots/20270102T161428Z-implementation-aa6b703a28e4.json
  implementation @ aa6b703a28e4 vs origin/release_26.2 (merge-base 11dcd0b704f7)
  first snapshot: 4 commits, 5 files, 19 hunks
```
