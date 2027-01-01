Run via claude-fable-5-2 at unspecified effort.

The Activity Bar tests now use three new shared helpers and three new inert DOM attributes in place of state classes and repeated click sequences, six tests gained screenshots, and all 17 of the branch's new or changed tests pass under Selenium.

# Polish E2E tests: selenium_activity_bar_tests

## Changed

All changes were folded into the commits they belong to; no commit was added, and the order and messages are unchanged. The first two commits keep their shas (`518a69ac412`, `e40529ca59a`); every later commit was rewritten. The branch head before polishing was `73bd2400ffe`, and is now `ef8ba6eb1fd`. Nothing was pushed.

**In `f67c3d330eb` "Add selectors and helpers for the Activity Bar and its More panel":**

- DOM decoration (inert attributes only):
  - `ActivityItem.vue`: `data-active` on `.activity-item`, from the same `isActive` prop that sets the `nav-item-active` style class.
  - `ActivityBarHeader.vue`: `data-description="close activity panel"` on the header badge while a side panel is open.
  - `ActivityBar.vue`: `data-activity-id` on the side panel's `FlexPanel`, holding the id of the activity that has the panel open.
- `navigation.yml`, `activity_bar` group: `active_item` and `close_panel` now use the new attributes instead of `.nav-item-active` and `.sidebar-opened`; new `open_panel(id)` targets the side panel while a given activity has it open.
- `navigates_galaxy.py`: `activity_bar_hide(id)` and `activity_bar_show(id)` (open More, click the star, wait for the bar to change), and `activity_bar_reset(confirm=True, screenshot_name=None)` (open More, click Reset, answer the dialog, wait for it to close).

**In the test commits:**

| Commit | Test | Change |
|---|---|---|
| `bda321ee655` | `test_hide_and_show_activity` | uses `activity_bar_hide` / `activity_bar_show` |
| `4dc877760e9` | `test_show_activity_hidden_by_default` | uses `activity_bar_show` |
| `cd7fe746655` | `test_open_activity_from_more_panel` | asserts the Visualization panel by id with `open_panel`; screenshots `activity_bar_more_panel`, `activity_bar_visualizations_panel` |
| `af4da68a670` | `test_search_more_panel` | screenshot `activity_bar_more_search_match` |
| `0c14b29d6c5` | `test_reset_restores_default_activities` | uses the three helpers; the confirm screenshot moved into `activity_bar_reset` |
| `c74e62d2ab0` | `test_bar_is_saved_per_user` | uses `activity_bar_hide` |
| `d585f3a7e2e` | `test_toggle_and_close_side_panel` | asserts the Tools and Visualization panels by id; screenshot `activity_bar_side_panel_closed` |
| `263541d99c6` | `test_workflow_editor_bar_is_separate` | uses the helpers; the screenshot now comes before the hide, while the Options panel is still open |
| `0d68ce9084d` | `test_activity_with_panel_and_page` | asserts the Multiview panel by id; screenshot `activity_bar_multiview_panel_and_page` |
| `7ec4ac1c661` | `test_masthead_logged_out_and_home_logo` | screenshot `masthead_logged_out` |
| `80b1ab37ab6` | `test_masthead_help_opens_about` | screenshot `about_page` |

Every Activity Bar test that shows a distinct state now captures one, all named `activity_bar_*`. `test_bar_is_saved_per_user` has none: its states are the ones `test_hide_and_show_activity` already captures. The tests have no sleeps.

## Not acted on

- **`_home_with_own_bar` stays in the test class.** It is used only in `test_activity_bar.py`, and `activity_bar_open_more` already retries for callers elsewhere.
- **Text checks in the masthead tests stay** (`"Login"`, `"Register"`, the user's name): the labels are what those tests assert.
- **`wait_for_xpath_visible('//h1[text()="Datatypes"]')` in `test_command_palette.py`** is a line the branch did not write; left alone.
- **No client refactor.** None would make these tests sturdier.
- **The new attributes were not mutation-tested.** The challenge step's mutations ran against the old selectors. The new selectors read the same props and store value, and all tests pass on both backends, but nobody re-ran the mutations.
- The helper commit's message does not list the three new attributes; reword it if that matters for review.

## Results

| Test | Playwright | Selenium |
|---|---|---|
| `test_activity_bar.py` (all 10) | pass | pass |
| `test_login.py::test_masthead_logged_out_and_home_logo` | pass | pass |
| `test_login.py::test_masthead_help_opens_about` | pass | pass |
| `test_login.py::test_masthead_logged_in` | not rerun (unchanged) | pass |
| `test_registration.py::test_logout` | not rerun (unchanged) | pass |
| `test_command_palette.py::test_enter_runs_the_selected_result` | not rerun (unchanged) | pass |
| `test_upload_activity_collection.py::test_upload_activity_paste_links_as_list_collection` | not rerun (unchanged) | pass |
| `test_tool_form.py::test_run_apply_rules_flatten_list_list_paired_from_menus` | not rerun (unchanged) | pass |

The Playwright run was on the working tree before the changes were folded into commits; the final head has the identical tree. The Selenium run was on the final head.

Other checks: vitest for `client/src/components/ActivityBar` passes (20 tests); prettier, eslint (one warning that predates the branch), ruff, black and isort are clean; `git merge-tree` reports no conflicts with `jmchilton/selenium_tool_form_tests` or `jmchilton/selenium_interactive_tool_tests` as fetched during this step. mypy on the changed files reports only the untyped-definition errors it reports across the whole test framework, none on the new helpers.

## Product bugs

None new. The screenshot move in `test_workflow_editor_bar_is_separate` is a consequence of the already recorded bug that the editor's Options panel closes when its activities change.
