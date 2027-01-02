Run via Claude Opus 5.6.

The browser test now renames the input before it checks the deleted one, because in the old order the rename proved nothing; the helpers and selectors stay as they are. Commit `23ce13063ee`.

**The test was not run after this change.** The form was about to change again, so the run was left for after that.

## What changed

The test checked and unchecked the deleted input first, which left it called `Table (2)`. Renaming the other input to `Reads` and back to `Table` then passed even if unchecked inputs still took names.

The order is now: open the form, rename to `Reads` and back to `Table` while the unchecked input is also called `Table`, check the deleted input and expect `Table (2)`, uncheck it, create the workflow. Both screenshots are still taken. The Codex review found the same gap.

`test_challenges_debrief.md` dropped a Vitest test because this browser test covered the rename. That was not true in the old order.

## What stays, and why

- **Helpers stay in the test file.** Only this file uses them, like `extract_workflow_label_step` beside them. The mixin in `framework.py` is for helpers that the notebook tests use too, and draft PR #24225 edits it.
- **No shared rename helper.** Inputs, outputs and steps each have three lines that type a name, confirm and wait for the dialog to close. Sharing them means changing two older helpers and running their tests, for little gain on a release branch.
- **No new attribute in the form.** The selectors find a card by the number of the dataset it shows. `navigation.yml` already uses `:has()` in three other places, and the remaining parts of the selectors match the entries around them. The cost: a card is only found once its dataset has loaded, and the helpers wait for that.
- **No sleeps to replace**, and the two screenshots are enough.

## Checks

- black and ruff have nothing to report on the changed file. No client file changed.
- Still to do: run `test_extract_input_named_like_deleted_dataset` against a new build of the form. To see that the rename step now works as a check, let `nameInput` count unchecked inputs: the test should fail at the rename back to `Table`. That is from reading the code, not from a run.
