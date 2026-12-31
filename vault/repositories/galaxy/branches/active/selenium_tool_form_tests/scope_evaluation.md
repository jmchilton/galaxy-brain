Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

**Recommendation: keep the scope as implemented.** Do not expand a third time and do not contract. None of the seven ideas left over from this round is both clearly valuable and cheap: one is already covered, one has no test tool, one can't be run locally, two are framework-wide changes, and the last two are low-value tests that would each cost another full review and hardening round. Hand off the remaining ideas as follow-ups.

# Scope evaluation, second round: selenium_tool_form_tests

Read from the worktree at `a191602cac3` and `git diff origin/dev...a191602cac3`: 29 commits on `origin/dev` at `288ae53ab7d` (which already has #25627 and #25628), 18 files, +417 −128. I ran no tests, servers or builds. Claims about coverage come from grep, and claims about behaviour from reading the client and `lib/galaxy/tools/parameters/basic.py`.

## Possible Decompositions

The branch adds about 420 lines. These are ways it could split, not a recommendation.

- **A. One PR.** As it stands: a baseline commit, 17 helper, refactor and test-framework commits, then eleven commits of one test each.
- **B. Driver fixes, then the rest.**
  1. `Baseline tests`, `assert_disabled` counting `aria-disabled`, and `PlaywrightElement.clear` leaving an empty input alone, with their unit tests (`has_driver.py`, `playwright_element.py`, `test/unit/selenium`). It stands alone.
  2. Everything else. `test_favorite_button_needs_login` and `test_run_disabled_until_required_dataset_available` need 1 under Selenium, and the list fills need it under Playwright.
- **C. By feature, four PRs.**
  1. Driver fixes, as in B1.
  2. Versions: `data-version` on the versions menu, `tool_form_select_version`, `tool_form_version`, `tool_form_wait_for_version`, the workflow editor's version switch routed through them (`test_workflow_editor.py`, `test_workflow_repository_tool_update.py`), and the badge test.
  3. Data inputs: `data-source` and `data-multiple`, the data select targets, the `ToolFormFiller` split and list support, `tool_form_selected_data`, `_new_datasets`, and the six dataset tests (two list fills, by label, a collection, Run disabled, rerun restoring).
  4. Favorites: `data-favorite` and the favorites toggle's `data-description`, the favorite targets and helpers, `tool_panel_search`, the populator's `_current_user`, `add_favorite` and `favorites`, the reorder test's move to targets, and the four favorite tests.
  2, 3 and 4 are independent of each other; 3 and 4 follow 1.
- **D. Refactors first.** The commits that add no test and only reroute existing ones land first: `tool_panel_search`, `_current_user`, the navigation.yml moves, the filler split, the editor's version switch. Helpers with their tests follow. The first PR then carries the whole client diff and no new coverage.

## Scope: as implemented

The two extracted tests plus two expansions: eleven E2E tests of the tool form (four on favorites, five on data inputs, one on the newer version badge, one on a rerun restoring several datasets), the helpers and targets they need, two driver fixes with unit tests, and five inert attributes.

| Pros | Cons |
|---|---|
| <ul><li>Mostly tests and test infrastructure, as asked. The client diff is five inert attributes and one value returned from a composable.</li><li>Every helper the first evaluation called single-use now has a second consumer.</li><li>The second hardening round is nearly finished; nothing has to be redone.</li><li>Already on `dev` after #25627 and #25628, and independent of the sibling branches.</li></ul> | <ul><li>29 commits for eleven tests is a long read for a reviewer.</li><li>The tool options menu still has only its Generate Tour entry tested.</li><li>Neither recorded product bug is pinned by a test; that is deliberate.</li></ul> |

## Scope: a small third expansion (not recommended)

Add one or two tests: copying the tool's link and id from the options menu, and removing a favorite from the panel's own star.

| Pros | Cons |
|---|---|
| <ul><li>Both are untested in the browser, and both use `cat1`.</li><li>`capture_clipboard` exists and two Selenium tests already use it.</li></ul> | <ul><li>Each costs another review, test challenge, polish and dual-backend run, for behaviour that rarely breaks.</li><li>The copied link's text is unit-tested in `Tool/utilities.test.ts`.</li><li>A favorited star in the panel has `opacity: 0` and `pointer-events: none` until its row is hovered for half a second (`Panels/Common/Tool.vue`), so the unfavorite test is the one most likely to flake.</li><li>The options menu items have no targets, so the test needs two more inert attributes or a new caller for `select_dropdown_item`.</li></ul> |

<details>
<summary>How the two tests would look, if John wants them later</summary>

- **`test_tool_form_copy_link_and_tool_id`**, `cat1`, anonymous. Open the form, click `tool_form.options`, click "Copy Link" inside `capture_clipboard()` and assert the text is `<galaxy url>?tool_id=cat1`. Do the same for "Copy Tool ID" and assert `cat1`. Then `self.get()` the copied link and wait for the form's version header. It pins `copyLink` and `copyId` in `Tool/utilities.js`, and that the link opens the tool.
- **`test_unfavorite_tool_from_tool_panel`**, `cat1`, registered user. Add the favorite by API, open the form, hover the panel's `tool_link(tool_id="cat1")`, click `favorite_tool_button_in_state(tool_id="cat1", favorite="true")`, then wait for the form's star to read `data-favorite="false"` and assert the API list is empty. It pins the panel star's remove path and the form following it.

</details>

## Scope: contract

Drop the second expansion, or the refactors the strict review asked for.

| Pros | Cons |
|---|---|
| <ul><li>Fewer commits to read.</li></ul> | <ul><li>Every test covers behaviour with no other E2E test, and each was shown to fail without it.</li><li>The refactors remove duplicated code at several sites; taking them out leaves a waiting and a non-waiting copy of the version switch.</li><li>It would discard a finished hardening round.</li></ul> |

## Ideas from this round, one by one

| Idea | Verdict | Why |
|---|---|---|
| A favorite surviving a reload | Covered | `test_unfavorite_tool_from_tool_form` adds favorites by API, loads the page and toggles from the loaded state. `test_favorite_tool_from_tool_form` checks the server's list after the click. A reload test would repeat both. |
| Unfavoriting from the panel's star | Follow-up | See the small expansion above: the star is hover-only, so it is the flaky half. |
| `min`/`max` on a multiple data parameter | No test tool | The only stock tools with one are `multi_data_param` and `multi_data_repeat`, both `min="1" max="1235"`. Below the minimum is the empty required input, which `test_run_disabled_until_required_dataset_available` covers. Above the maximum needs 1,236 datasets or a new test tool. The client does not check the count; the server does (`basic.py`, "at least N datasets are required"), so this is better as an API test. |
| Deleting `select_dropdown_item` | Follow-up | It has no caller in this tree, but `galaxy.selenium` ships as its own package, and `galaxy_ui_driver` still calls it until it is restacked on this branch. Removing a public method is its own small change. |
| A populator helper for `create_list_in_history(...).json()["output_collections"][0]` | Follow-up | 29 sites in 15 files, three of them in `test_tool_form.py` and only one added by this branch. A helper that reroutes three sites leaves 26; rerouting all of them is a framework-wide change across API and integration tests. |
| Removing the sleep in the Tool Shed version-switch test | Leave | The test needs a Tool Shed install and can't run here. The branch already changed that test once without running it; a second blind change adds risk for one saved second. |
| Copying the tool's link and id | Follow-up | See the small expansion above. |

## Other branches

Nothing recommended here touches another branch's work, since nothing is added.

- **`tool_form_job_count`** and **`issue_20657_input_processing_mode`** both edit `test_tool_form.py` and `navigation.yml` and already conflict with `dev`. Keeping this branch's size fixed keeps their rebases from growing.
- **`selenium_paired_list_swapped_26_2`** and the later standing-branch groups (interactive tools, Activity Bar, masthead, flatten) are untouched.
- **`galaxy_ui_driver`** calls `select_dropdown_item` in its own `tool_form_select_version`. That call goes away when it is restacked on this branch, which is a second reason to leave the helper alone for now.

## Follow-ups to carry in the hand-off

- A test of the options menu's Copy Link and Copy Tool ID.
- A test of removing a favorite from the panel's star, once someone has checked the hover on both backends.
- Tests for the two incubating issues, to be written with their fixes: [`tool_form_newer_version_badge_noop`](../../../issues_incubator/incubating/tool_form_newer_version_badge_noop/index.md) and [`tool_panel_no_results_lists_all_tools`](../../../issues_incubator/incubating/tool_panel_no_results_lists_all_tools/index.md).
- Delete `select_dropdown_item` after `galaxy_ui_driver` is restacked.
- A populator helper that returns the created collection, applied across the test suite.
- The sleep in `test_workflow_repository_tool_update.py`, by someone who can run it.
