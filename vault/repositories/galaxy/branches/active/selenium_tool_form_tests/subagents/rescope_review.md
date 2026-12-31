# Review of the second expansion

Nothing blocking. I acted on five of the seven findings, refuted one and left one.

Acted on:

- **The version wait was written four times as a polled getter.** A `tool_form.tool_version_is` target and `tool_form_wait_for_version` replace it, and `tool_form_select_version` now waits for the form to reload before returning.
- **Test name.** `test_run_disabled_until_required_data_selected` became `test_run_disabled_until_required_dataset_available`.
- **The panel-star test relied silently on `tool_open` leaving a search active.** A comment says so.
- **`favorite_tool_button` and `favorited_tool_button` differed by a letter.** The second became `favorite_tool_button_in_state(tool_id, favorite)`.
- **`restored()` could raise on a re-render.** It reads the selection through `retry_call_during_transitions`.

Not acted on:

- **Run clicked without waiting for it to be enabled** (refuted). `tool_form_execute` clicks through `wait_for_and_click`. Selenium's clickable wait skips an `aria-disabled` element since `_element_to_be_clickable`, and Playwright's click waits for the element to be enabled.
- **Hid literals.** Correct in a fresh history and the same style as the neighbouring tests.

<details>
<summary>Full review</summary>

Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

# Rescope review: selenium_tool_form_tests, second expansion

Reviewed `git diff 83ac2688773..HEAD` (8 commits: `12c05c23fc4`, `3c7fe5c79a6`, `aa1cac51da4`, `27068eae224`, `676a0e85dc8`, `738c0164f8b`, `fb131249292`, `792a4290bd3`) in `/home/ubuntu/projects/worktrees/galaxy/branch/selenium_tool_form_tests`. Read only: I ran no browser tests, servers or builds. `ruff check` on the two Python files and `git diff --check` pass. Every claim below comes from reading the tests, the helpers and the client code.

**Verdict: nothing blocking.** The expansion follows the branch rules: two helper/selector commits ahead of the tests, one test per commit, no client change (both new targets use markup already on `dev` or added earlier on this branch), and each test fails without the behaviour it names. The findings are one reuse improvement, two small race hardenings and naming nits.

## Findings, by priority

### 1. The version wait is written out four times; make it a target or a helper (medium, reuse)

`lib/galaxy_test/selenium/test_tool_form.py:449, 459, 466, 468` all read `self._wait_on(lambda: self.tool_form_version() == X, "...")`.

- `_wait_on` defaults to `JOB_COMPLETION` (45 s) and polls a getter. A parameterized target does the same with the driver's own wait on both backends, and matches the pattern this branch already uses for `favorite_button_in_state`:
  `tool_version_is: '[data-description="galaxy tool version"][data-version="${version}"]'`, then `tool_form.tool_version_is(version=...).wait_for_visible()`.
- Better still, have `tool_form_select_version` (`lib/galaxy/selenium/navigates_galaxy.py:2893`) wait for the header to show the version it switched to. Today it returns straight after the menu click, and `_run_multiple_version_test_tool` (`test_tool_form.py:830`) clicks Run at once. `requestTool` sets `disabled` while the new version loads (`ToolForm.vue:381`), and a click on an `aria-disabled` GButton does nothing, so that is a latent race in `test_rerun_with_non_latest_version` and in the new badge test's first half. It predates the expansion, but `tool_form_version` is what makes it cheap to close.
- `tool_form_version` then keeps one real caller: reading `latest` at `test_tool_form.py:456`.

### 2. `test_run_disabled_until_required_data_selected`: Run is clicked without waiting for it to be enabled (low to medium, flakiness)

`test_tool_form.py:240-242`. After `error.wait_for_absent_or_hidden()` the test calls `tool_form_execute()`. Neither backend's clickable wait counts `aria-disabled`, so a click that lands while `runButtonDisabled` is true is a silent no-op and the test then spends 45 s in `history_panel_wait_for_hid_ok(2)` with an unhelpful failure.

- In the common path this is safe: the error clears and `disabled` goes false from the same `onUpdate` response (`ToolForm.vue:251-268`).
- The risk is a second `onUpdate`. Every history poll that sees a change calls `setLastUpdateTime` (`watchHistory.js:79`), and each one disables Run for the length of a build request. `new_dataset(wait=True)` returns when the dataset is ok, so one change is the usual case, not a guaranteed one.
- Fix: wait for the button to be enabled before clicking. There is no `assert_enabled`/`wait_for_enabled` in `lib/galaxy/selenium`; a `_wait_on` over the button's `aria-disabled`, or a target `execute_enabled: 'button#execute:not([aria-disabled="true"])'`, would do. It also makes the test assert what its name says: that Run becomes enabled.

The dependence on history polling itself is fine: the active interval is 3 s and `wait_for_absent_or_hidden` waits 10 s (`DATABASE_OPERATION`). It would only stretch if the page were hidden, which a single headless tab is not.

### 3. `test_run_disabled_until_required_data_selected`: name says "selected", behaviour is "available" (low, naming)

The user selects nothing; the form picks the new dataset. The commit subject ("until a required dataset is available") is right and the test name is not. Suggest `test_run_disabled_until_required_dataset_available`.

`execute.assert_disabled()` at `:237` passes for any cause of a disabled Run (loading, immutable history, credentials). Asserting the error text first ties it to validation well enough; no change needed. The text assertion has precedent at `test_tool_form.py:525` and names which error is showing, so I would keep it.

### 4. `test_favorite_tool_from_tool_panel_search` depends on `tool_open` leaving a search active (low, clarity)

`test_tool_form.py:929-936`. The panel only renders a star for a non-favorite while a search is active (`ToolSection.vue:373, 388`: `showFavoriteButton || searchActive`). The test never searches; it relies on `tool_open` typing `id:cat1` (`navigates_galaxy.py:2648`). If `tool_open` ever clears its search or opens the tool another way, the star is gone and the failure will not explain why.

- Fix: either call `self.tool_panel_search("id:cat1")` explicitly, or add a one-line comment that `tool_open` leaves the search active and the star only shows in search results.

On the hover question: the click is not on a hover-gated element. `tool-favorite-button-hover` (opacity 0, `pointer-events: none`) is only applied once the tool is a favorite (`Tool.vue:83`), so the unfavorited star in search results is plainly visible and clickable. After the click it becomes hover-gated, and `wait_for_present` is the right wait, as the comment says. The API assertion is safe: the store is set from the PUT's response (`userStore.ts:357-358`), so the UI cannot flip before the server has saved.

### 5. Two `tool_panel` star targets that differ by one letter (low, naming)

`client/src/utils/navigation/navigation.yml:605-606`: `favorite_tool_button` and `favorited_tool_button`. Both are added by this branch, so they can still be shaped freely. `tool_form` already has the clearer pair `favorite_button` / `favorite_button_in_state(favorite=...)`. Suggest `favorite_tool_button` plus `favorite_tool_button_in_state(tool_id, favorite)` and drop `favorited_tool_button` (two callers, `test_tool_form.py:907, 935`).

`tool_panel.favorite_tool_button` against `tools_list.favorite_tool_button` (`navigation.yml:635`) is not confusing: same concept, two components, each under its own namespace. Placement of both new targets is right; `newer_version` sits beside `tool_version`.

### 6. `restored()` can raise instead of retrying (low, flakiness)

`test_tool_form.py:489-491`. `selected.all()` followed by `.text` on each element: if the form re-renders between the two (a history poll triggers `onUpdate`), Selenium raises `StaleElementReferenceException`, and `wait_on` does not catch exceptions, so the wait fails outright. The window is small and the history is already terminal when the form opens. Cheap fix if wanted: catch the stale exception in `restored` and return False, or use `retry_call_during_transitions`.

### 7. Hid literals mixed with looked-up hids (nit)

`test_tool_form.py:211-212` (5, 4) and `:483-497` (4, 6, 7) use literals while the same tests read `first["hid"]` for inputs. They are correct for a fresh history and match the earlier sibling `test_tool_form_fill_multiple_data_parameter_runs_one_job`. The collection test's `third["hid"] + 1` is the sturdier form and is right (`out1`, `out2` follow the last input). Not worth changing unless the tests are touched anyway.

## Domain points checked, no finding

- **`test_tool_form_fill_multiple_datasets_by_label` exercises the label path.** `"1: first.txt"` is not all digits, so `_as_hid` returns None and `_select_data` goes through `tool_set_value` and `_assert_selected` (`tool_form_filler.py:112-119`), not `_select_data_by_hid`. The filler clears the multiselect first, so a label that selected nothing would fail both `_assert_selected` and the `first\nsecond\n` content check. Mixing a label and an hid in one list is a fair extra.
- **`test_tool_form_fill_collection_for_multiple_data_parameter_runs_one_job` fails without the reduction.** A mapped-over collection gives two jobs; without collection mode hid 3 is not an option at all. The scope evaluation also suggested asserting no implicit output collection; the job count already covers it.
- **`test_rerun_restores_multiple_datasets` pins order legitimately.** `multi_data_param` concatenates `f1` in order, so order is part of what the job did, and the final content check pins the same thing through the rerun's output. A form that showed defaults fails `restored`.
- **`test_newer_version_badge_switches_to_latest`.** `newer_version.assert_absent()` right after `tool_form_version()` is not vacuous: the badge and the version span render in the same template from the same props (`FormCardSticky.vue:47-66`), and the header is not swapped out while a version loads (`ToolCard` never passes `is-loading`), so there is no stale-header race either. The click on the rerun form works because `routeToTool` pushes `/?tool_id=...&version=latest` (`route.ts:34`), a different route from the rerun's; after a menu switch the route is unchanged, which is the recorded bug. The comment in the test says so. Note for the issue record, not the test: clicking the badge on a rerun also drops the rerun's parameters, since it routes to a plain tool form.
- **`tool_form_version` against the old menu scan.** The old check was a substring match (`"Selected 0.1"` would also match `0.1+galaxy6`); the new one is exact, so it is stricter. What is lost is E2E coverage of the versions menu's "Selected <version>" check mark (`ToolVersionsButton.vue:41`); nothing else in `lib/galaxy_test/selenium` reads it. The menu and the header take the same `version` prop, so the loss is cosmetic. `data-version` is on `dev`, not added here.
- **Commit messages.** Accurate and in the branch's style. `12c05c23fc4` adds a helper and reroutes an existing test in one commit, and says so. `aa1cac51da4` explains why the badge is clicked on a rerun. No changes suggested beyond the test rename in finding 3.
- **Review focus list.** No function-level imports, no obvious comments (the three added comments each explain a non-obvious choice), no weakened tests, no unit tests added for coverage. Nothing security-related seen.

</details>
