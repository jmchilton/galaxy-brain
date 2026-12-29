# Review of the Datasets list expansion

Run via Claude Fable 5.2 at default effort.

The review of the three commits added by the re-scope found nothing blocking and two low-severity points, and I acted on both.

- **Shared history picker helper.** `datasets_list_copy_selected_to` repeated the "click the history, wait for the modal to close" pair from `history_panel_switch_to`. Both now call a new `history_selector_modal_select(history_id)`. `test_history_panel_switch_history` passes with it.
- **Copy test checks the selection clears.** It now waits for Copy Selected to go away after the copy, as the delete test does for Delete Selected.

Not acted on:

- `lib/galaxy_test/selenium/upload_activity_helpers.py` has the same two-line pair. It is outside this branch's files, so it was left.

<details>
<summary>Details</summary>

Static read of `e6215fa4b66..HEAD`; nothing was run by the reviewer.

Findings:

1. Low, reuse, `navigates_galaxy.py` `datasets_list_copy_selected_to`: the same pair sits in `history_panel_switch_to` and in `upload_activity_helpers.py`. A change to the modal's markup needs three edits.
2. Low, assertion strength, `test_datasets_list.py` copy test: a regression that left the row selected after copying would pass.

Checked and found fine:

- **Reads straddling a reload.** `GTable` keys rows by index, and delete and copy reload with `load(true)`, which keeps the table mounted under an overlay. The row count and row 0's cells change in one patch, so the waits on row 1 going or appearing are sound gates.
- **Row order.** The list sorts by `update_time` descending and leaves out deleted datasets; a copy only adds a row, so it sorts first.
- **Covered click targets.** Toasts appear after the last click in each test.
- **Selectors.** The bulk buttons use existing ids; `row_select` and `selected_row` use GTable's own row id and classes.
- **History link test is not vacuous.** It asserts the linked history is not current before the click, and an unapplied `hid:1` filter would leave hid 2 showing.
- **Both backends.** Only smart-component calls and existing helpers are used.

</details>
