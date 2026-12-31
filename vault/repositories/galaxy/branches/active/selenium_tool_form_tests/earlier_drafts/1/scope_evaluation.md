Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

**Recommendation: one more modest expansion.** Add five E2E tests of untested behaviour, one test of the form filler's label path and one small helper (items 1 to 6 below), all on stock test tools, with no client change. The branch then stays what the request asked for: mostly new tests and test infrastructure. Record two incubating issues instead of pinning the favorites oddities. Nothing should be contracted.

# Scope evaluation: selenium_tool_form_tests

Read from the branch ref `selenium_tool_form_tests` at `1256ddc445c` (16 commits on `origin/dev`, 15 files, +283 −99). The worktree's `HEAD` was detached mid-rebase while I read, so nothing here depends on it. I ran no tests, servers or builds; every "untested" claim below comes from grep, and every "should work" claim from reading the client, so the implementer has to confirm each behaviour before pinning it.

## Possible Decompositions

The branch is about 280 added lines. These are ways it could split, not a recommendation.

- **A. One PR.** As it stands: baseline unit tests, two driver fixes, helpers and selectors, five E2E tests.
- **B. Driver fixes, then the rest.**
  1. `Baseline tests`, `assert_disabled` counting `aria-disabled`, `PlaywrightElement.clear` on an empty input, with their unit tests (`has_driver.py`, `playwright_element.py`, `test/unit/selenium`). Stands alone, and fixes a Selenium and Playwright disagreement for every test.
  2. Everything else, which needs 1 for `test_favorite_button_needs_login` under Selenium and for the list fill under Playwright.
- **C. By feature, three PRs.**
  1. Driver fixes, as in B1.
  2. Favorites: `data-favorite` and `data-description="show favorites"`, the `tool_panel` and `tool_form` favorite targets, `tool_form_toggle_favorite`, `tool_panel_show_favorites`, `tool_panel_search`, the populator's `add_favorite` and `favorites`, the reorder test's move to navigation targets, and the three favorite tests.
  3. Data inputs and versions: `data-source` and `data-multiple`, the data mode and select targets, list support in `tool_form_fill`, `tool_form_select_version` with the whole-text `select_dropdown_item`, and the two dataset tests.
  2 and 3 are independent of each other; both follow 1.
- **D. Selectors first.** The four inert attributes, the `navigation.yml` moves and the two refactors that only reroute existing tests (`test_tool_panel_search.py`, `_select_data_by_hid`) land first with no new test; helpers and tests follow. This isolates the only client diff, at the cost of a first PR with no new coverage.

The recommended expansion fits any of these: items 1, 2, 5 and 6 go with the data input piece, item 3 with versions, item 4 with favorites.

## Scope: as implemented

The two extracted tests, plus the first expansion: removing a favorite from the form, the anonymous form, a list fill of a `multiple="true"` parameter, populator helpers for favorites, two driver fixes and four inert attributes.

| Pros | Cons |
|---|---|
| <ul><li>Already hardened: four reviews, a test challenge and an E2E polish apply as is.</li><li>Passes on Playwright and Selenium locally.</li><li>Merges cleanly with the three sibling branches.</li></ul> | <ul><li>Five E2E tests for 16 commits; helpers and selector work outweigh the coverage.</li><li>Several helpers have one consumer and an obvious second next to them that no test uses: `tool_form_select_version`, the collection branch of `_fill_data`, the label path in a list, `assert_disabled` on `aria-disabled`.</li><li>The reviews listed about a dozen adjacent gaps and none were taken after the first expansion.</li></ul> |

## Scope: recommended second expansion (items 1 to 6)

Six tests and one helper that give the branch's own helpers a second use: a collection reduced into a multiple input, rerun restoring a multiple selection, the newer-version badge, favoriting from the panel's star, Run disabled while a required input is empty, and a label in a list fill. Roughly 120 test lines, four `navigation.yml` targets, one small helper, no client change.

| Pros | Cons |
|---|---|
| <ul><li>Each test covers UI behaviour with no E2E test on `dev` or on any of the excluded branches.</li><li>Every item reuses a helper this branch adds, so the helpers stop being single-use.</li><li>No new inert attributes: the badge already has `data-description="newer tool version"`, and the panel star has `data-tool-id` and this branch's `data-favorite`.</li><li>Stock tools only (`multi_data_param`, `multiple_versions`, `cat1`); no Celery, Docker or Tool Shed.</li></ul> | <ul><li>Six more items to run on both backends, one browser process at a time on a tight host.</li><li>Items 2 and 5 assert behaviour I could only read, not run; either may turn up a product bug, which is then recorded and the test dropped.</li><li>More lines in `test_tool_form.py`, where `tool_form_job_count` and `issue_20657_input_processing_mode` already conflict with `dev`.</li></ul> |

<details>
<summary>Items, ranked by value</summary>

Where I looked for existing coverage, for every item: `lib/galaxy_test/selenium` and `test/integration_selenium` on `origin/dev`, `jmchilton/selenium_workflow_tests`, `jmchilton/selenium_upload_history_tests`, `jmchilton/selenium_paired_list_swapped_26_2`, `jmchilton/galaxy_ui_driver`, `jmchilton/tool_form_job_count` and `jmchilton/issue_20657_input_processing_mode`; and client vitest specs under `client/src/components/{Tool,Form,Panels,ToolsList}`.

### 1. `test_tool_form_fill_collection_for_multiple_data_parameter_runs_one_job`

- **Behaviour.** A list collection picked for a `multiple="true"` data parameter is reduced: one job gets every element.
- **Tool.** `multi_data_param`.
- **Steps.** `create_list_in_history(history_id, contents=["a1\n", "a2\n"], wait=True)`, one more dataset `third`; `home()`; `tool_open("multi_data_param")`; `tool_form_fill(data={"f1": hdca["hid"], "f2": third["hid"]})`; `tool_form_execute()`; wait for the two outputs.
- **Asserts.** `out1` content is `a1\na2\n`; `len(history_jobs_for_tool(history_id, "multi_data_param")) == 1`; no implicit output collection is created.
- **Needs.** Nothing new. `_fill_data` already enters collection mode for a collection hid and clears a multiple select; no test reaches that branch on a multiple field.
- **Fails without it.** Yes: mapped over instead, there are two jobs; with one element only, the content differs.
- **Coverage today.** `test_workflow_extraction.py` reduces through the API only. `issue_20657_input_processing_mode` adds `test_data_input_reduction_hint`, which selects a flat list for `f1` and asserts hint text but never runs the tool. Do not assert hint text here, so the two don't overlap. `test_tool_form_harness.py` lists `multi_data_param` test 0 (one dataset), and is skipped without `GALAXY_TEST_E2E_TOOL_TESTS` and Celery.

### 2. `test_rerun_restores_multiple_datasets`

- **Behaviour.** Rerun of a job that took two datasets in one multiple input shows both selected, and running it again gives the same output.
- **Tool.** `multi_data_param`.
- **Steps.** Three datasets by populator; `run_tool("multi_data_param", inputs={"f1": [{"src": "hda", "id": first}, {"src": "hda", "id": second}], "f2": {"src": "hda", "id": third}})`; wait; `home()`; `hda_click_primary_action_button(out1_hid, "rerun")`.
- **Asserts.** The texts of `tool_form.parameter_data_selected(parameter="f1")` are two tags starting `1: ` and `2: `, under `retry_assertion_during_transitions`; then `tool_form_execute()` and the new `out1` equals `first\nsecond\n`, with two jobs for the tool in total.
- **Needs.** Nothing new (`parameter_data_selected` exists).
- **Fails without it.** Yes, if rerun keeps one dataset or none.
- **Coverage today.** Rerun tests cover an integer (`test_rerun`), one pinned dataset (`test_data_options_pinned_via_rerun`), a deleted input and a collection element. None covers a multiple selection.
- **Risk.** Read only. If rerun drops a dataset, that is a product bug: record it and leave the test out.

### 3. `test_newer_version_badge_switches_to_latest`, and a `tool_form_version()` helper

- **Behaviour.** A form on an older version shows "Newer version available"; clicking it loads the latest version.
- **Tool.** `multiple_versions` (0.1, 0.1+galaxy6, 0.2).
- **Steps.** `home()`; `tool_open("multiple_versions")`; badge absent and version is `0.2`; `tool_form_select_version("0.1")`; wait for version `0.1`; badge visible; screenshot; click it; wait for version `0.2`; badge absent.
- **Needs.**
  - `navigation.yml`: `tool_form.newer_version: '[data-description="newer tool version"]'` (the attribute is already in `FormCardSticky.vue`).
  - `NavigatesGalaxy.tool_form_version() -> str`, reading `data-version` from the existing `tool_form.tool_version` target. Use it in `test_rerun_with_non_latest_version` in place of its loop over `.dropdown-menu.show a.dropdown-item` and `raise Exception`, in the helper commit. That removes two raw selectors and gives `tool_form_select_version` something to wait on.
- **Fails without it.** Yes: no badge, or a click that does nothing, leaves the version at `0.1`.
- **Coverage today.** `ToolCard.test.js` and `FormCardSticky.test.js` check the badge and the route with a mocked router. No E2E test references the badge.
- **Why it ranks here.** It is the direct neighbour of `tool_form_select_version` and of the `tools_change_version` FAQ this group came from.

### 4. `test_favorite_tool_from_tool_panel_search`

- **Behaviour.** The star next to a search result in the tool panel adds a favorite, and the open form's star follows.
- **Tool.** `cat1`. Class `TestLoggedInToolForm`.
- **Steps.** `home()`; `tool_open("cat1")` (the panel now shows the `id:cat1` result with its star, since stars show for search results); `tool_form.favorite_button_in_state(favorite="false").wait_for_visible()`; click `tool_panel.favorite_tool_button(tool_id="cat1")`.
- **Asserts.** `tool_panel.favorited_tool_button(tool_id="cat1").wait_for_present()`; `tool_form.favorite_button_in_state(favorite="true").wait_for_visible()`, which is the cross-component part; `dataset_populator.favorites()["tools"] == ["cat1"]`.
- **Needs.** `navigation.yml`: `tool_panel.favorite_tool_button: '.tool-favorite-button[data-tool-id="${tool_id}"]'`. Use `wait_for_present` on the favorited star: once favorited it gets the hover-only class and is transparent until hovered.
- **Fails without it.** Yes.
- **Coverage today.** The form's star (this branch) and the tool discovery view's button title (`test_tool_discovery_view.py`, which says in its docstring that the click is not exercised). The panel's star has none. Both the test challenge and the polish debrief list this gap.
- **Not included.** Removing from the panel's star: it needs a hover over a `pointer-events: none` element and would be the flaky half.

### 5. `test_run_disabled_until_required_data_selected`

- **Behaviour.** With a required data input empty, Run is disabled and the field says why; once a dataset exists, Run is enabled.
- **Tool.** `cat1`, in an empty history.
- **Steps.** `home()`; `tool_open("cat1")`.
- **Asserts.** `tool_form.parameter_error(parameter="input1")` text is `Please provide a value for this option.`; `tool_form.execute.assert_disabled()`; then `dataset_populator.new_dataset(history_id, wait=True)`; `tool_form.execute.wait_for_clickable()`; the error is absent; `tool_form_execute()` and hid 2 is ok.
- **Needs.** Nothing new. It is a second, real consumer of this branch's `assert_disabled` fix: the Run button is disabled through `aria-disabled`, so on `dev` this assertion fails under Selenium.
- **Fails without it.** Yes, if validation stops disabling Run.
- **Coverage today.** `test_rerun_deleted_dataset` asserts the same error text after a mode switch but never checks Run. `tool_form_job_count` disables Run for mismatched batches and a multi-job remap, which is a different cause; it does not cover an empty required input.
- **Risk.** Read only: confirm that the error shows on load without a click, and that the form refreshes on the history change without a reload. If it needs a reload, use `home()` and `tool_open` again.

### 6. A dataset label in a list fill (infrastructure)

- **What.** `tool_form_fill`'s docstring says a list may hold option labels such as `"3: reads.fq"`. No test passes one, and the Codex review found that the server searches dataset names, not the hid-prefixed label, so the documented form may only work for options already loaded.
- **How.** A small test of its own, so the existing list tests keep one concern each: `test_tool_form_fill_multiple_datasets_by_label`, `multi_data_param`, `tool_form_fill(data={"f1": [f"{first['hid']}: {first['name']}", second["hid"]], "f2": third["hid"]})`, same content and job-count asserts.
- **Outcome either way.** If it passes, the docstring is proven. If it fails, fix the helper or correct the docstring to what works; that is a helper change, not a product change.
- **Raised by.** Normal review (finding 12), test challenge, Codex P1.

</details>

## Scope: larger expansion (add items 7 to 9)

The recommended set plus the tool options menu's Copy Link and Copy Tool ID, searching within favorites, and an optional data input left empty.

| Pros | Cons |
|---|---|
| <ul><li>Covers the tool options menu, which only has the Generate Tour entry tested.</li><li>`capture_clipboard` already exists, so item 7 needs no new infrastructure.</li></ul> | <ul><li>Item 8 sits next to the empty-favorites behaviour that should not be pinned, and has vitest coverage.</li><li>Item 9 mostly repeats what the harness would cover and what the API tests already do.</li><li>Pushes the branch past a dozen tests; a third round of dual-backend runs for lower value.</li></ul> |

<details>
<summary>Items 7 to 9</summary>

### 7. `test_tool_form_copy_link_and_tool_id` (take it if the first six go smoothly)

- **Steps.** `tool_open("cat1")`; inside `capture_clipboard()`, click `tool_form.options` and `select_dropdown_item("Copy Link")`; assert the text is `<galaxy url>?tool_id=cat1`; repeat with `Copy Tool ID` and assert `cat1`; then `self.get(copied_link)` and assert the form shows `cat1` (`tool_form.tool_version` visible and `tool_form.execute` present).
- **Needs.** Nothing new; `select_dropdown_item` matches whole text since this branch.
- **Fails without it.** Yes.
- **Coverage today.** `Tool/utilities.test.ts` checks the link string with a mocked clipboard. No E2E test opens the options menu except `tool_form_generate_tour`.

### 8. `test_tool_panel_search_within_favorites`

- Favorites `cat1` and `multi_data_param` by API; `tool_panel_search("#favorites multi")`; only `multi_data_param` shows. Covered at unit level by `ToolBoxSearch.test.ts`, and a query with no match falls into the "No results found above the whole toolbox" behaviour. Low value; leave out.

### 9. `test_optional_data_input_left_empty`

- `data_optional` with a compatible dataset in the history: the form does not pre-select it, and the output holds `INPUT None`. The form's "optional accepts empty" branch has no E2E test, but API tests and the env-gated harness cover the run. Low value; leave out.

</details>

## Scope ideas considered and not recommended

Every idea in the reviews and debriefs is accounted for here or above.

- **Linked versus unlinked batch inputs** (normal review idea 4). Not reachable from the tool form: the Linked/Unlinked switch renders only for `BATCH.ENABLED` variants, which are `module_data` and `module_data_collection`, the workflow forms (`variants.ts`). Matching batch sizes belong to `tool_form_job_count`.
- **Rerun of a batch job** (half of normal review idea 1). The rerun form of one batch output shows that job's single input; nothing batch-specific to assert. The multiple-selection half is item 2.
- **A `min="1"` multiple input cleared to nothing** (idea 2). Same validation as item 5, which is the simpler setup.
- **Favorite state after a reload** (idea 5, test challenge). Covered already: `test_unfavorite_tool_from_tool_form` adds favorites by API, loads the page and toggles from the loaded state; a star loaded as "not favorite" would add instead of remove and the test would fail.
- **Anonymous favorites toggle title** (idea 6). A text assertion on a title the tooltip blanks on hover.
- **View Tool source, Download, See in Tool Shed** (idea 6). Admin only, a config flag or a Tool Shed.
- **Hidden versions missing from the versions menu.** Unit-tested in `ToolCard.test.js`; marginal.
- **Removing the last favorite while filtered** (test challenge, polish). Looks like a bug; see the issues below.
- **List fill under the "column select" preference** (Codex P1). `FormSelectMany` is a different widget that the filler has never driven for single values; a filler feature for its own branch.
- **Favorite tests on a reused account** (Codex P2). By design; per-test users.
- **Moving `tool_form_*` out of `navigates_galaxy.py`** (thermo-nuclear 6). Right direction, but it rewrites untouched code and would conflict with three open sibling branches; its own branch after they merge.
- **Composing repeated `navigation.yml` fragments, proxying `playwright_locator`, a helper for `ARIA_DISABLED_SCRIPT`** (thermo-nuclear 7 to 9). Small, and each is a framework-wide change.
- **A fixture unit test of a successful list fill** (test challenge). The E2E tests exercise the real widget.
- **Favoriting tags or EDAM sections, and the My Tools landing.** A separate feature area from the tool form; the reorder test already touches it.
- **Contracting.** Nothing in the branch is gxui-only or unused: each helper and target has a test consumer, and the two driver fixes have unit tests that fail on `dev`.

## Incubating issues to recommend (not tests)

- **An empty favorites filter lists the whole toolbox under "No results found".** The debriefs say the same holds for any search with no results, so this may be one design question: should a search or filter with no matches show an empty panel? Worth one incubating issue, low priority, phrased as that question.
- **Every favorite star has the id `favorite-tool`**: the form's star and one per panel row, from `useToolsListCardActions`. Duplicate ids are invalid HTML and force scoped selectors in tests. A second small incubating issue, or a line in the first.

## Notes for the implementer

- **Order.** Keep "Baseline tests" first. The `tool_form_version()` helper and the two new targets go in helper commits ahead of the tests; then one test per commit.
- **Placement.** Put the new tests beside this branch's own tests in `test_tool_form.py` (the `tool_form_fill` block, the rerun block, `TestLoggedInToolForm`) to keep `git merge-tree` clean against the three sibling branches; recheck it.
- **Hint text.** Assert none in the new tests. `issue_20657_input_processing_mode` rewrites the hints.
- **Selenium.** Items 4 and 5 are the ones most likely to differ by backend: a transparent star, and `aria-disabled`.
- **If a behaviour turns out broken** (most likely items 2 and 5), drop that test and record the bug; the expansion still holds with four tests.
