Run via claude-fable-5-2.

# Test challenges debrief

I changed nothing. The branch adds no tests: it adds one helper call to an existing E2E test, one helper and one selector. Each challenge was checked against commit `924d773d688` by reading the code; no browser was run. `ruff` and `black --check` pass on the two Python files.

Not acted on:

- A new E2E test that the pair names are readable with a side panel open: it would fail until the client is fixed, and the client fix is out of scope here. It belongs with the fix for the incubating issue `paired_builder_pair_names_clipped`.
- Closing the panel in `test_build_paired_list_manual_matched` too, so its screenshot shows the names: that test passes on both backends, and the change needs a browser run for a cosmetic gain.
- A shared upload helper for the three manual-pairing tests (left over from `backport_24113_icon_listeners_26_2`): unrelated to this failure and would grow the branch.
- A helper that closes the panel only if it is open: the strict one fails loudly if the upload flow stops leaving the panel open, which is what we want to learn.

## Details

### Unit and API tests

None in the branch, so the unit test and API helper challenges do not apply. No "Baseline tests" commit is needed: no test file or set of tests is new.

### The changed E2E test

`test_build_paired_list_swapped` in `lib/galaxy_test/selenium/test_collection_builders.py`.

- Best practice (`doc/source/dev/writing_tests.md`, the two vault E2E notes): the new code uses a `navigation.yml` selector and `SmartTarget` waits, sits in the existing `UsesUploadActivity` mixin, and adds no sleep, timeout or raw selector. The `panel` selector follows the form of the other activity panel selectors (`.activity-panel[data-description=...]`) and matches `UploadPanel.vue`.
- The assertion is unchanged: `_assert_pair_in_row` still reads both names through `wait_for_text`, and the test still checks the created collection through the API.
- Fails without the change, at its own assertion: yes under Selenium. Without `upload_activity_close()` the test times out in `_assert_pair_in_row` waiting for the forward name to be visible (fork run 52807733946 on the base). Under Playwright it passes with or without the change, so only a Selenium run proves the fix.
- `upload_activity_close()` waits for the panel to be visible, clicks the activity, then waits for the panel to go. It has no caller that could find the panel closed. If `_open_upload_activity` ever reaches the panel through the settings fallback, the helper times out with a clear selector in the message.
- The helper has one caller. That is acceptable: it is three lines, named for what it does, and the other tests that upload and then read layout-dependent content are its likely next users.

### Missing E2E tests

The test now avoids the narrow layout, so nothing guards the clipped names a user sees with a side panel open. That is recorded in the initial debrief and the incubating issue. When the cell is fixed, removing the `upload_activity_close()` call turns this test into that guard under Selenium; no new test is needed then.

### One-off repro

Remove the `self.upload_activity_close()` line and run the swap test under Selenium at the default 1280 px window: it times out waiting for `[data-description="forward dataset name"]` to be visible.
