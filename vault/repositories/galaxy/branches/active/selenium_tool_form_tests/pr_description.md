Follow-up to 🔀 #24331 - eleven browser tests of the tool form (favorites, several datasets in one parameter, reruns, the newer version badge, a disabled Run), with `tool_form_fill` taking a list of datasets; tests, test helpers and inert `data-*` attributes only.

On `dev`, no browser test clicks a favorite star. The tests near it only look at the star in the tool discovery view, or reorder favorites that were added through the API, and the docstring of `TestToolDiscoveryViewLoggedIn` says "Actual exercise of the favorite feature would be great". No browser test puts a data parameter into Multiple datasets mode, selects several datasets for a `multiple="true"` parameter, reruns a job that took several, clicks the "Newer version available" badge, or checks that the tool form's Run is disabled while a required dataset is missing. `tool_form_fill` selects one dataset or collection per parameter.

| Favoriting from the panel's star | Two datasets in a `multiple="true"` parameter | An older version, with the badge |
| --- | --- | --- |
| ![Tool panel searched for id:cat1 with the star beside the Concatenate result filled and its tooltip reading Remove from Favorites; the star in the open tool form's header is filled too](screenshots/tool_panel_search_result_favorited.png) | ![The multi_data_param form with datasets 1 and 2 as tags in Data 1 and dataset 3 in Data 2](screenshots/tool_form_fill_multiple_data_parameter.png) | ![The multiple_versions form at version 0.1 with an orange Newer version available badge under its title](screenshots/tool_form_newer_version_available.png) |

***No product behavior changes, and no product bug is fixed: the tests pin what `dev` already does. The client changes are five attributes that nothing but tests reads (`data-source`, `data-multiple`, `data-favorite`, `data-description`, `data-version`) and test selectors in `navigation.yml`.***

***The first eighteen commits are a baseline test commit, two fixes to the browser test driver, and helper and refactor commits; each of the eleven after them adds one test; the last removes a helper left without callers.***

| Test | In the browser | Checked afterwards |
| --- | --- | --- |
| `test_favorite_tool_from_tool_form` | Click the form's star, then filter the panel to favorites | The star fills, the filter swaps a searched-for tool for the favorite, and the API lists `cat1` |
| `test_unfavorite_tool_from_tool_form` | With two favorites, click the form's star for one | That tool leaves the filtered panel, the other stays, and the API lists only the other |
| `test_favorite_tool_from_tool_panel_search` | Click the star beside a search result | The panel's star and the open form's star both read as favorited, and the API lists `cat1` |
| `test_favorite_button_needs_login` | Open a tool form anonymously | The form has no star and the panel's favorites toggle is disabled |
| `test_tool_form_fill_multiple_datasets_runs_one_job_each` | Fill `cat1`'s input with two datasets | Batch mode hint, two jobs, one output per input |
| `test_tool_form_fill_multiple_data_parameter_runs_one_job` | Fill a `multiple="true"` parameter with two datasets | One job, whose output concatenates both in order |
| `test_tool_form_fill_multiple_datasets_by_label` | The same, naming one dataset by its option label | The output concatenates both |
| `test_tool_form_fill_collection_for_multiple_data_parameter_runs_one_job` | Pick a list collection for a `multiple="true"` parameter | One job, whose output concatenates the list's elements |
| `test_rerun_restores_multiple_datasets` | Rerun a job that took two datasets in one parameter | The form selects both, in order, and running it gives the same output |
| `test_newer_version_badge_switches_to_latest` | Switch to version 0.1, run it, rerun the output, click the badge | No badge on the latest version, a badge on 0.1, and the click moves the rerun's form to the latest |
| `test_run_disabled_until_required_dataset_available` | Open `cat1` in an empty history, then add a dataset through the API | The input's error and a disabled Run; then the error goes and the tool runs |

***All eleven pass under both browser backends: Playwright, the only one pull request CI runs them under, and Selenium, in the manual run of the weekly Selenium job linked under Risks.***

***Two of the leading commits change the driver for every browser test, not only these: Selenium's `assert_disabled` now counts `aria-disabled`, which is all a disabled `GButton` sets and which Playwright's check already counted, and Playwright's `clear()` leaves an already empty input alone, as Selenium's does. Each has a unit test that fails on one backend without it.***

***The tests cover the paths in the table, not every path: the badge is clicked only on a rerun's form, because after a switch from the versions menu it does nothing on `dev`, and the star in the tool discovery view is still not clicked.***

<details><summary>What the leading commits change for test authors</summary>

- **Several datasets in one fill.** `tool_form_fill(data={"input1": [1, 2]})` puts the field into Multiple datasets mode and selects each item, by hid or by option label. A list for a field without that mode raises a `ValueError` naming the parameter. A pick by label is checked against the label the form shows, since an unmatched search still selects its first result; the shown label may end in the "(as ...)" Galaxy appends for an implicit conversion or another source.
- **Reading a selection.** `tool_form_selected_data(parameter)` returns the labels a data parameter shows as selected, in order, and retries while the select re-renders. The filler's own checks use it.
- **Tool versions.** `tool_form_select_version(version)` picks the version from the versions menu by a `data-version` on the item and waits for the form to reload; `tool_form_wait_for_version` and `tool_form_version` read the form's header. `workflow_editor_set_tool_version` calls the first, since the editor shows a step in the same card, so the workflow editor's version switches now wait as well. Two fixed sleeps in `test_editor_tool_upgrade` go.
- **Favorites.** `tool_form_toggle_favorite` clicks the form's star and waits for its `data-favorite` to flip; `tool_panel_show_favorites` filters the panel. The populator gains `add_favorite` and `favorites`, and `test_tool_panel_favorites_reorder_my_panel` moves onto them and onto `navigation.yml` targets.
- **Panel search.** `tool_panel_search(query)` is the clear-then-type that `tool_open` did inline.
- **Data mode buttons.** The Single, Multiple and Collection buttons of a data field are found by `data-source` and `data-multiple`; the tooltip blanks the `title` the selectors matched on while it shows.
- **Older servers.** `galaxy.selenium` also drives servers that lack the new attributes, so each changed selector keeps a second branch matching what they render.
- **Removed.** `select_dropdown_item`, which matched a menu item by its translated text and whose four callers all picked a tool version, and the duplicate `workflow_editor.tool_version_button` target.

</details>

<details><summary>What the tests leave alone</summary>

- The badge test clicks the badge on a rerun's form. After a switch from the versions menu, clicking the badge does nothing on `dev`; no test here pins that and this PR does not change it.
- The unfavorite test keeps a second favorite, so the filtered panel never becomes empty; with no favorite left the panel lists every tool, which this PR does not change.
- The star on a card in the tool discovery view is still only looked at, not clicked.
- Removing a favorite from the panel's own star is not tested: a favorited star in the panel is hidden until its row is hovered.
- The favorites tests compare the user's whole list of favorite tools, so they need the fresh user that CI and the local runner register for each test.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- Under Selenium, `assert_disabled` now passes for an element that is only `aria-disabled`. The two existing calls in browser tests, both in `test_collection_edit.py`, can only go from failing to passing.
- Under Playwright, `clear()` on an empty input no longer presses Delete or focuses the input. A test that relied on either would change; the browser test runs linked here show none.
- `select_dropdown_item` leaves `galaxy.selenium`, which ships as its own package. It has no caller left in this repository, and a GitHub code search of default branches turned up none outside it.
- A pick by option label in `tool_form_fill` now fails if the form shows a different label, other than one with Galaxy's "(as ...)" suffix; before, it kept whatever the search selected first. The tool form harness picks by label; its workflow runs on this PR and passed all 80 of its tests on the fork ([run](https://github.com/jmchilton/galaxy/actions/runs/53058704259)).
- The selector branches for servers without the new attributes were checked against those servers' markup, not run against one.
- Pull request CI runs these tests under Playwright only. A manual run of the weekly Selenium job on the fork ([run](https://github.com/jmchilton/galaxy/actions/runs/53058701581)) passed all eleven; its one failure, `test_build_paired_list_swapped`, is in a file this PR does not change, fails on `dev` too and is fixed on `release_26.2` by 🔀 #25634.
- `test/integration_selenium/test_workflow_repository_tool_update.py` now switches its step's version through `workflow_editor_set_tool_version` and needs a Tool Shed, so it was not run locally. Both of its tests passed in the Integration Selenium job on the fork ([run](https://github.com/jmchilton/galaxy/actions/runs/53058704291)), which pull request CI also runs.
- `total_disk_usage` in the populator now reads the current user through a shared helper: a failed request fails through `assert_status_code_is_ok` instead of `raise_for_status`.

</details>

<details><summary>Risk Review Advice</summary>

The parts worth a look are the two driver changes, in `has_driver.py` and `playwright_element.py`, because every browser test goes through them, and `ToolFormFiller._fill_data` in `tool_form_filler.py`, which now decides a data field's mode before it selects. The five attributes are on `FormDataContextButtons.vue`, `FavoritesButton.vue`, `ToolFavoriteButton.vue` and `ToolVersionsButton.vue`; `useToolsListCardActions.ts` returns the `isFavorite` it already computed so the star can carry it.

</details>

## Context

Builds on 🔀 #24331, which added `tool_form_fill`, and follows the sibling test PRs 🔀 #25627 and 🔀 #25628. Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), where the favoriting and multiple datasets tests were first written to cover what its `gxui` CLI drives; the CLI is not in this PR. Alternative kept on 🌿[selenium_tool_form_tests_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_tool_form_tests_alt_original_scope) - the extraction alone: three helper commits and the two tests from `galaxy_ui_driver`, without the driver fixes or the other nine tests. Alternative kept on 🌿[selenium_tool_form_tests_alt_first_expansion](https://github.com/jmchilton/galaxy/tree/selenium_tool_form_tests_alt_first_expansion) - an earlier state with five of the eleven tests, before the version helper waited for the form and served the workflow editor, and before the tests of the badge, reruns, label fills, collections, a disabled Run and the panel's star. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? The user here is a developer with a failing test, and nearly every new helper names the field, selector or version it was waiting for.
  <details>

  - Passing a list to a field that takes one dataset raises `ValueError`: "input1 takes one dataset or collection, not [3, 62]" (`tool_form_filler.py:106`).
  - A wrong pick reports what the field shows, for example "f1 shows [...], not hid 3" (`tool_form_filler.py:117` and `:135`).
  - `tool_form_select_version`, `tool_form_wait_for_version` and `tool_form_toggle_favorite` time out with the selector, which contains the expected version or favorite state.
  - Selenium's `assert_disabled` names the element that is enabled or missing (`has_driver.py:242` and `:246`).
  - Playwright's `assert_disabled` names the element that is enabled, as Selenium's does (`has_playwright_driver.py:411`), and the timeout for a data field's mode button gives the button's selector (`tool_form_filler.py:159`).

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. All five drive a real browser against an HTML fixture and check the outcome, with no mocks.
  <details>

  - `test_assert_disabled_by_aria_disabled` and `test_assert_disabled_fails_when_enabled` check the verdict on a button in the page.
  - `test_clear_empties_an_input` reads the input's value, and `test_clear_of_an_empty_input_presses_no_key` reads the page's own log of key presses.
  - `test_fill_refuses_a_list_for_a_field_without_multiple_datasets_mode` calls the public `tool_form_fill` and matches the error a test author would see.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes. The first commit, `b1182dbeb36`, only adds two tests of behavior `dev` already has.
- [x] Are the comments free of excess archeology? Yes. The added comments and docstrings describe current behavior, not earlier versions of the code.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? Two test comments mention current product behavior that is recorded as a bug, to explain why the test is set up as it is.
  <details>

  - `test_tool_form.py:455` says the newer version badge does nothing after a switch from the versions menu, which is why the test clicks it on a rerun's form.
  - `test_tool_form.py:909` says the panel lists every tool when no favorite is left, which is why the test starts with two favorites.
  - Four other comments explain fallbacks for older Galaxy servers, which `galaxy.selenium` also drives: `navigation.yml:611`, `:1116` and `:1181`, and `navigates_galaxy.py:2965`.

  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_tool_form_tests/pr_checklist/). Run via Claude Opus 5.6 (claude-opus-5-6) at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as implemented: no third expansion and no contraction.</summary>

The scope is two tests extracted from `galaxy_ui_driver` plus two expansions: eleven tests, the helpers and targets they need, two driver fixes with unit tests, and five inert attributes. Every helper has more than one consumer. Seven further ideas were weighed and left as follow-ups, among them removing a favorite from the panel's hover-only star, a test of the options menu's Copy Link and Copy Tool ID, and a populator helper for a created collection that 29 sites would use. The report lists four ways to split the commits and recommends none. It left `select_dropdown_item` in place as a follow-up; the last commit here removes it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_tool_form_tests/scope_evaluation/). Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Nothing blocking and no structural regression; of seven findings, four and part of a fifth were acted on.</summary>

The versions-menu switch existed four times and is now one helper that the workflow editor's helper calls. `tool_form_selected_data` reads a data parameter's selection once, with a retry, in place of a check with an `exact` flag. `_new_datasets` replaces repeated dataset setup in seven tests, and a hand-rolled read of the form's version became `tool_form_wait_for_version`. Not acted on: `tool_panel_show_favorites` is a one-line pass-through, and the favorites tests stay split between the file's anonymous and logged-in classes instead of moving to a file of their own.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_tool_form_tests/thermo_nuclear_review/). Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Every test stood as written in the final round; the three unit tests of new behavior fail without the branch's code.</summary>

With `dev`'s driver code restored, `test_assert_disabled_by_aria_disabled` fails under Selenium, `test_clear_of_an_empty_input_presses_no_key` fails under Playwright with a recorded Delete, and the list refusal test fails with no `ValueError`. Each of the eleven browser tests was read against the client for what would make it fail: a single selection gives no batch hint and one job, a mapped-over collection does not give one concatenated output, a rerun restoring one dataset or the wrong order never satisfies its wait. The two `assert_absent` checks were checked for races. Not covered: the badge after a switch from the versions menu, an emptied favorites filter, and a reused login, under which the favorites tests would toggle the wrong way.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_tool_form_tests/test_challenges_debrief/). Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Five findings in the final round; two fixed, three left with reasons.</summary>

Fixed: a pick by option label accepted any selected label that started with the one asked for, so a missing label could select another dataset, and the workflow editor's version switch returned before the form reloaded. Left: the favorites tests share state when one configured login is reused across tests, which CI and the local runner do not do; an empty collection picker blocks a switch to Multiple datasets, on a path no test takes; and list fills do not work with the column select preference, which the filler has never supported for any data field.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_tool_form_tests/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>A baseline test commit, two driver fixes and eight commits that only rework existing code sit ahead of the helpers and the tests.</summary>

Two refactorings of existing code were moved ahead of the feature commits, one rewritten so that no commit adds a helper a later one removes; the tree was unchanged by the reordering. Three of the reworks are not behavior-neutral: `tool_form_selected_data` strips labels and retries while the select re-renders, `total_disk_usage` fails through `assert_status_code_is_ok`, and `_clear_multiselect_tags` loops until no tag is left instead of at most twenty times. Each of the eleven test commits adds one test method and nothing else.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_tool_form_tests/baseline_refactor/). Run via Fable 5.2 at unspecified effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] This is a refactoring of components with existing test coverage.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
