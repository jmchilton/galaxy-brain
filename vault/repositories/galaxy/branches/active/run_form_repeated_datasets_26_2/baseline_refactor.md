# Baseline refactoring

Run via opus.

**One small refactoring comes before the fix: the option of a matched dataset is built in one place.** The branch has the four commits recommended below, and the unit tests pass after the second and the third.

The rest was written before the change, at `d9e8be76016`, and describes the history then.

## The three commits now

| Commit | Right? |
| --- | --- |
| `6738a45b282` Baseline tests | Yes. It only tests what the base branch does |
| `e0354bb835e` The mark on options | Yes. It changes what the API sends, also for tool forms, so it should be reviewed on its own. It has no test and no reason in its message |
| `d9e8be76016` The fix | Yes. Rule, form, note and tests belong together |

## Recommended history

1. **Baseline tests**, as now.
2. **New: build the entry of a matched dataset in one place** (`basic.py`). `_page_hda_matches` and `_pin_live_hda_inputs` both build the name "x (as tabular)" from the match. Move that into `_make_hda_match_entry`, without the mark. Nothing changes for the client. The code is in finding 1 of the [review](thermo_nuclear_review.md).
3. **The mark on options.** With commit 2, one line in the helper marks listed and pinned datasets. Collections stay as they are.
   - Add the three unit test lines from the same finding.
   - Say why in the message, for example: "The workflow run form needs this to tell which of several inputs takes a dataset as it is. Tool forms get the key too and ignore it."
4. **The fix**, with the clearer loop, the single computed value in `FormElement.vue`, the new note text, and the open change to `test_workflows.py` (`result_list`, `genome_list`).

## Not recommended

- **A separate commit for `defaultToFirstOption` in `FormData.vue`.** Nothing sends the attribute for data inputs before the fix, and only the browser tests of the fix cover it. Alone, it would be untested code without a use.
- **A separate commit for the note.** Without it, inputs would be empty for no visible reason.
- **Moving the `validation_error` selector.** It had no user, and its replacement `input_error` is used only by the new test.
- **Moving the rerun check to the baseline.** It is part of a browser test that needs the fix.

## Checked

The helper and the mark together pass all 23 tests in `test_data_parameters.py`, with the new lines. Commit 2 alone wasn't run.
