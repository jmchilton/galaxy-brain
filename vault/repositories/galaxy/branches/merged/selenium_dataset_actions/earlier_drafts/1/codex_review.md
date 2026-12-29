# Codex review

Run via gpt-6.3-astra.

Codex raised five findings. Three were confirmed and fixed, and two had already been fixed by the test challenge. Codex's local sandbox failed, so it reviewed the pushed head `1eaf32984e4` on GitHub, not the hardened local head; the triage below was done against the local code.

Acted on:

- **Datasets list search race (P1).** `datasets_list_rows` counts the rows and then waits on each cell. A debounced search rebuilds the table, so a read that straddles it could wait on a cell that is gone, and a timeout is not retried by `retry_assertion_during_transitions`. The test now waits for the second row to be absent before reading the filtered list.
- **`history_panel_item_show_error` reimplemented item expansion (P3).** It now calls `history_panel_ensure_showing_item_details`.
- **`history_panel_filter_text` rebuilt an existing selector (P3).** It now returns `components.history_panel.search.wait_for_value()`, which is scoped to the current history panel.

Not acted on, already fixed before the review's findings were triaged:

- **Error report test duplicated `run_detect_errors` (P3).** The test challenge had switched to the populator.
- **Mock email setup duplicated `test_password_reset.py` (P3).** The test challenge had switched to the existing `ConfiguresMockEmails` mixin.

The three affected tests passed under Playwright after the fixes: `test_datasets_list.py`, `test_history_related_filter.py::test_history_related_filter` and `test_dataset_error_report.py`.

<details>
<summary>Details</summary>

Coverage note from Codex: "Local sandbox initialization failed and escalation requests were rejected. Reviewed the matching jmchilton/galaxy GitHub branch at 1eaf32984e4, confirmed seven commits ahead of the specified base. Could not independently verify local HEAD or run browser tests."

1. **P1, test-flakiness, `lib/galaxy/selenium/navigates_galaxy.py` `datasets_list_rows`.** "Search for 'first' with first.txt and second.txt displayed. The helper counts two rows immediately before the debounced search starts. The replacement table contains only row 0. Reading row 1 times out even though the UI has returned the correct result." CONFIRMED: `DatasetList.vue` swaps the table for a loading block while a search runs, and `DelayedInput` debounces the query.
2. **P3, reuse, `test/integration_selenium/test_dataset_error_report.py`.** Use `dataset_populator.run_detect_errors`. CONFIRMED on the old head; already fixed.
3. **P3, reuse, `history_panel_item_show_error`.** "The duplicate implementation can toggle an expanded item closed if its action button has not rendered yet." CONFIRMED.
4. **P3, reuse, `history_panel_filter_text`.** `history_panel.search` in `navigation.yml` is the same input scoped to `#current-history-panel`. CONFIRMED.
5. **P3, reuse, mock email configuration.** CONFIRMED on the old head; already fixed with `ConfiguresMockEmails`.

</details>
