Run via gpt-6.2-sol at high effort.

Codex raised seven findings on the first expansion (head `7bab01624a2`); five were fixed, one was declined and one was left as outside the branch.

Codex could not start its sandbox, so it read the pushed branch instead of the worktree. The two were the same commit.

## Not acted on

- **The bar can be clicked before the user's saved activities load.** Declined. Closing it properly needs a readiness marker in the DOM driven by the store, which is more than an inert attribute. The tests wait for the logged-in masthead and the More button, and `activity_bar_open_more` retries; the sequence Codex describes needs the user hash to arrive after both.
- **`TestCollectionEdit._wait_for_and_select` duplicates `history_panel_wait_for_and_select`.** True, and older than the branch, which only renamed a call inside it. Left for a separate cleanup.

## Details

| Finding | Verdict | What was done |
| --- | --- | --- |
| `test_bar_is_saved_per_user` logs the first user back in with the default password, so it fails when the suite runs as a configured account | Confirmed: `framework.py` `login()` uses `GALAXY_TEST_SELENIUM_USER_EMAIL` and its password | The test registers both of its users itself |
| Readiness check can finish before saved preferences load | Plausible, not reproduced | Declined, above |
| Panel assertions accept any panel in the wrapper | Confirmed: every side panel renders `.activity-panel` | Tools, Visualization and Multiview are each asserted by an element only that panel renders |
| Flatten test accepts pairs with the wrong members | Confirmed: `create_nested_collection` gives both members the same contents | The test uploads distinct forward and reverse contents and compares each output member's content |
| `wait_for_path` fails on an explicit default port | Confirmed: it compared whole URLs | It compares the parsed path and requires an empty query |
| `data-active` duplicates `.nav-item-active` | Confirmed | Attribute removed; the selector uses the class that draws the highlight |
| Duplicate selection helper in `test_collection_edit.py` | Confirmed, pre-existing | Not acted on, above |
