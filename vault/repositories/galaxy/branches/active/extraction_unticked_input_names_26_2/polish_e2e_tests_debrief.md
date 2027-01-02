Run via Claude Opus 5.6.

The selectors of an input card are now described once in `navigation.yml`, and renaming an input uses the rename helper that Galaxy already has; what the two browser tests do is unchanged. Commits `e5d616099f7` and `032a5757370`.

Both passed with Playwright afterwards, at `6eea1ee688d`.

## What changed

Only the helpers of `test_extract_input_named_like_deleted_dataset`:

- **`workflow_extract.input_card`** in `navigation.yml` has the card of a dataset, with its checkbox, title and rename pencil. Before, three entries repeated the same long selector. The selectors come out the same as before.
- **`rename_modal_rename("input", name)`** types the name and confirms it, as for histories, workflows and pages. The Codex review found that the test's own lines repeated it. `input_rename_input` and `input_rename_confirm` are gone from `navigation.yml`.

In the first round I said that sharing a rename helper meant changing two older helpers. That was wrong for inputs: I had missed this one. The older helpers for outputs and steps could use it too, but they are not from this branch, and #24225 edits the file with the one for outputs.

`test_extract_starred_outputs_with_same_name` is unchanged.

## What to look at in the run

- **The rename steps**, to `Reads` and back to `Table`. The shared helper empties the field with a script, and clicks the confirm button of the first window it finds. From the code, no other open window in this form has one.
- **The first check after the form opens**, which is the first use of `input_card`.

## What stays, and why

- No sleeps to replace, and each test takes screenshots.
- No new attribute in the form. The cards, stars and labels can all be found with what is there.
- `schema.ts` was not regenerated, because it is out of date on the base.

## Overlap with #24225

In a trial merge, `navigation.yml` no longer conflicts, because the new entries are not beside the ones that #24225 adds. The form, its test and `types.ts` still do. The mixin in `framework.py` is not touched.

## Checks

- Ran the three helpers with a stand-in for the browser: they ask for the same card selectors as before, and call the shared rename helper.
- black, ruff and prettier have nothing to report.
