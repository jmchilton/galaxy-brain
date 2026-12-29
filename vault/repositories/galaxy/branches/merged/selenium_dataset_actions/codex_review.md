# Codex review

Run via gpt-6.3-astra.

Codex raised five findings on the ten-commit branch at `0478dda7f16`. I acted on three and left two. Its local sandbox failed again, so it read the pushed branch on GitHub after confirming the head; the review was static.

Acted on:

- **Copy Selected would pass if every row were copied (P2).** The copy test had one dataset. It now has a second, unselected one, and asserts the target history gets only the selected dataset.
- **The search could not tell dataset names from history names (P2).** `first` matched both `first.txt` and `first history`. The test now searches `first.txt`.
- **The change-datatype test reopened the editor without waiting for the history item (P3).** It now calls `history_panel_wait_for_hid_ok` after `home()`, as the auto-detect test beside it does.

Not acted on:

- **Copy Link compares against an unnormalized URL (P2).** It fails only when the test URL carries an explicit default port (`https://host:443/`). CI and local runs use non-default ports, and other tests compare against `build_url` the same way.
- **The history-link test doesn't use `history_panel_filter_text` (P3).** Deliberate: that helper comes from the Show Related Items commit, and the Datasets list commits are kept splittable into their own PR. The test uses `history_panel.search.wait_for_value()`, which is on `dev`.
- The shared "reopen and check datatype" helper Codex suggested with the third finding. The existing auto-detect test holds its components in locals, and two four-line sequences didn't justify rewriting it.

After the fixes, all four tests in `test_datasets_list.py` and `test_history_dataset_change_datatype` passed under Playwright.

<details>
<summary>Details</summary>

Coverage note from Codex: "Reviewed all 12 changed files using the GitHub fallback after the local sandbox failed to initialize and automatic approval failed. Confirmed branch HEAD 0478dda7f16 and ten commits since 395f2e4ecab. Static review only. Neither browser backend was executed."

1. **P2, test-coverage, `test_datasets_list.py` copy test.** "Change onBulkCopy to pass rows.value directly to copyHistoryItems. With the current fixture the test stays green, while a user selecting one of two datasets gets both copied." CONFIRMED.
2. **P2, test-coverage, `test_datasets_list.py` search.** "A regression that searches history names instead of dataset names returns first.txt for first and no rows for matches nothing." CONFIRMED.
3. **P2, correctness, `test_dataset.py` Copy Link.** "Set GALAXY_TEST_EXTERNAL_FROM_SELENIUM to https://galaxy.example.org:443/. A correct clipboard URL starts with https://galaxy.example.org/, while build_url returns https://galaxy.example.org:443/." CONFIRMED as stated, but it needs a configuration nothing uses; NEEDS-DECISION if John wants it normalized.
4. **P3, reuse, history-link test bypasses `history_panel_filter_text`.** CONFIRMED as a fact; left by design.
5. **P3, reuse, datatype tests duplicate the reopen-and-check sequence with different waits.** CONFIRMED for the missing wait; the helper extraction was not done.

</details>
