Run via gpt-6.2-sol at high effort.

# Codex review

Seven findings. I verified each against the code, fixed five and left two.

Fixed:

- **`tool_form_select_version` could switch to the wrong version.** The menu lists `0.1+galaxy6` ahead of `0.1` and the item was matched by substring. `select_dropdown_item` takes `exact=True` and the helper uses it.
- **A dataset label in a list could be skipped silently.** The label path did not check what ended up selected. `_select_data` now asserts the selection for labels as it did for hids.
- **The favorites toggle target had no fallback for older servers.** It matches the new `data-description` or the `aria-label` older servers have.
- **Clearing a multiple field stopped after 20 datasets.** The loop now runs until none are left.
- **The two dataset tests could pass with a duplicate job.** Each now asserts the tool's job count in the history.

Not acted on:

- **List filling with the "column select" form preference.** A multiple data field then renders a different widget, which `tool_form_fill` has never driven for single values either. Supporting it is a filler feature of its own.
- **The favorite tests assume a user with no favorites.** True, and by design: each test registers its own user, as the tool panel's favorites reorder test does. They would toggle the wrong way against one configured, reused account.

Codex could not run a local shell and reviewed the same 16 commits through the GitHub comparison of `e5a2d71` to `2e5f674`.

<details>
<summary>Full findings</summary>

### P1 A dataset label outside the loaded options can be silently skipped

`lib/galaxy/selenium/tool_form_filler.py:110` (correctness, certain)

List entries that are labels go through `tool_set_value` and `select_set_value`. The latter presses Enter when no exact visible option exists and returns without checking what was selected. A full label includes the HID prefix, but the server searches dataset names and only searches HIDs for all-digit queries. The HID path already handles pagination and checks that the selection took effect.

Failure: With HID 1 named `reads.fq` outside the loaded page and HID 200 available, fill a batch input with `["1: reads.fq", 200]`. The first search returns no matching option, the second selects HID 200, and the helper returns with HID 1 missing.

### P1 Version switching can select a different version with the requested prefix

`lib/galaxy/selenium/navigates_galaxy.py:2887` (correctness, certain)

`select_dropdown_item` clicks the first substring match, and `ToolVersionsButton.vue` lists newer versions first. The new helper duplicates the workflow editor's version-switch sequence. Both callers need the same exact version match.

Failure: Open the `multiple_versions` fixture at `0.2` and call `tool_form_select_version("0.1")`. The helper clicks `Switch to 0.1+galaxy6` before reaching `Switch to 0.1` and reports success.

### P1 List filling times out when a multiple-data field uses column select

`lib/galaxy/selenium/tool_form_filler.py:145` (correctness, certain)

`_enter_data_mode` waits for `.multiselect` before looking for the mode button. `FormSelection.vue` renders `FormSelectMany` instead of `FormSelect` when the user prefers column select. Both the initial wait and the later option-selection paths require the simple-select DOM.

Failure: Set the form preference to Default to column select, open `multi_data_param` with compatible datasets in the history, and call `tool_form_fill(data={"f1": [1, 2]})`. The field accepts multiple datasets, but the helper times out waiting for a dropdown that never renders.

### P2 The favorites toggle selector has no fallback for older servers

`client/src/utils/navigation/navigation.yml:606` (compatibility, certain)

`tool_panel_show_favorites` requires the new `data-description` attribute. The previous `FavoritesButton.vue` already exposes `aria-label="Show favorite tools"`, which can identify the same button on servers without the new attribute.

Failure: Use the updated driver against a Galaxy server at the comparison base. `tool_panel_show_favorites()` times out even though the favorites toggle is visible and enabled.

### P2 List filling can leave previously selected datasets in the field

`lib/galaxy/selenium/tool_form_filler.py:92` (correctness, certain)

The list path relies on `_clear_multiselect_tags`, which stops after 20 removals even when tags remain. The subsequent HID checks verify that each requested dataset is present and do not detect leftover selections.

Failure: In simple-select mode, start with 21 selected datasets in a multiple-data field and fill it with two different HIDs. One old tag survives, and the tool receives three datasets.

### P2 Favorites tests depend on account state they leave behind

`lib/galaxy_test/selenium/test_tool_form.py:804` (test-isolation, certain)

The framework can reuse an account configured through `GALAXY_TEST_SELENIUM_USER_EMAIL`. The add test toggles `cat1` without establishing its starting state, both tests assert the complete favorites list, and neither restores the account's preferences.

Failure: Run the add test twice against the same configured account. The first run leaves `cat1` favorited. The second run removes it and times out waiting for it to appear in the favorites panel.

### P2 The dataset tests can pass when execution creates duplicate jobs

`lib/galaxy_test/selenium/test_tool_form.py:179` (test-coverage, certain)

The batch test checks the contents of HIDs 3 and 4, and the multiple-parameter test checks HIDs 4 and 5. Neither verifies how many jobs the tool created, even though `history_jobs_for_tool` already provides that check.

Failure: If batch execution enqueues a third job after the two correct jobs, or the multiple-parameter submit enqueues a duplicate after the correct job, all asserted datasets still have the expected contents and the tests pass.


Coverage note: The local shell failed to initialize and the escalation request failed. I reviewed all 15 changed files in the matching 16-commit GitHub comparison from e5a2d71 to 2e5f674. The local refs could not be verified. No browser tests, servers, or client builds were run.

</details>
