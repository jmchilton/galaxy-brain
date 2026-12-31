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

- **Several datasets in one fill.** `tool_form_fill(data={"input1": [1, 2]})` puts the field into Multiple datasets mode and selects each item, by hid or by option label. A list for a field without that mode raises a `ValueError` naming the parameter. A pick by label is checked against the label the form shows, since an unmatched search still selects its first result.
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
- A pick by option label in `tool_form_fill` now fails if the form shows a different label; before, it kept whatever the search selected first. The tool form harness picks by label, and its workflow runs on this PR.
- The selector branches for servers without the new attributes were checked against those servers' markup, not run against one.
- Pull request CI runs these tests under Playwright only. SELENIUM_RUN_SENTENCE
- `test/integration_selenium/test_workflow_repository_tool_update.py` now switches its step's version through `workflow_editor_set_tool_version` and needs a Tool Shed, so it was not run locally. INTEGRATION_SELENIUM_SENTENCE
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

AGENTIC_CHECKS

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] This is a refactoring of components with existing test coverage.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
