# Re-scope debrief

The first scope evaluation ([earlier_drafts/1/scope_evaluation.md](earlier_drafts/1/scope_evaluation.md)) recommended a modest expansion: the Datasets list had no other E2E coverage on `dev`, and the branch already added its selectors and helpers but tested it only as a read-only table.

The original seven commits are kept as [`selenium_dataset_actions_alt_original_scope`](alts/original_scope.md) at `e6215fa4b66`. Three commits were added on top, one test each, all in `lib/galaxy_test/selenium/test_datasets_list.py`:

- **Test deleting datasets from the Datasets list.** Selects a row, Delete Selected, confirms; the row goes, the bulk buttons go, and the API shows that dataset deleted and the other not.
- **Test copying datasets from the Datasets list.** Selects a row, Copy Selected into another history; the list shows both rows, the selection clears, and the API shows the copy with its content in the target.
- **Test the Datasets list's history link.** Clicks a row's history link; the current history switches and the panel is filtered to that dataset.

No Vue changes were needed. The commits add four `datasets` selectors and four `datasets_list_*` helpers, plus `history_selector_modal_select`, which `history_panel_switch_to` now also uses.

A [review of the three commits](subagents/rescope_review.md) found two low-severity points, both fixed. All four tests in `test_datasets_list.py` pass under Playwright, as does `test_history_panel_switch_history`.

Noticed and left alone: the bulk delete confirmation reads "delete 1 datasets" for a single row.
