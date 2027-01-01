Follow-up to 🔀 #25627 and 🔀 #25628 - nineteen browser tests: eighteen of Galaxy's application shell (the Activity Bar and its More panel, the panels beside it, the masthead) and one of Apply Rules; tests, test helpers and inert attributes only.

On `dev`, the Activity Bar has no browser test of its own. Tests click its buttons on the way to somewhere else, or check that one button or its badge is showing; none hides or shows an activity, searches or resets the More panel, checks that each user keeps their own bar, or looks at what an anonymous user gets. None collapses the history panel, resizes a panel, or loads a page with `hide_panels` or `hide_masthead` (one test checks that the window manager puts them in an iframe's URL). Tests use the masthead to log in and out, register, and open the command palette or the window manager; none checks what it shows logged in against logged out, its logo or its Help link, and `test_logout`'s one assertion about it uses a selector that matches nothing, so it cannot fail.

| The workflow editor's own bar and Options panel | An activity with a panel and a page | An activity shown from More, opened |
| --- | --- | --- |
| ![The workflow editor with its own Activity Bar of Attributes, Search, Inputs, Tools, Workflows, Report, Changes, Save, Save as and Upgrade, and the Workflow Options panel listing the optional ones with stars](screenshots/activity_bar_workflow_editor_options.png) | ![History Multiview highlighted on the Activity Bar, with the Select Histories side panel open beside the History Multiview page](screenshots/activity_bar_multiview_panel_and_page.png) | ![Rule-based Data Import added to the Activity Bar and highlighted, with the Rule Based Data Import page in the center](screenshots/activity_bar_rules_shown_and_active.png) |

***No product behavior changes and no product bug is fixed: every test pins what `dev` already does.***

***Nothing a user sees changes: the client edits are six uses of two attributes that only tests read, `data-activity-id` and `data-description`, on three Activity Bar components, and test selectors in `navigation.yml`.***

The first six commits are two renames, the selectors and helpers, and the changes to existing tests in three files; each of the nineteen after them adds one test.

***All nineteen pass under both browser backends: Playwright, which pull request CI runs, and Selenium, run by hand on the fork (both runs are linked under Risks).***

| Test | In the browser | Checked afterwards |
| --- | --- | --- |
| `test_hide_and_show_activity` | Unstar Libraries in the More panel, reload, star it again | Libraries leaves the bar, stays off after a reload, and comes back |
| `test_show_activity_hidden_by_default` | Star Rule-based Data Import and click it on the bar | It is not on the default bar; once shown, the click opens its page and marks it active |
| `test_open_activity_from_more_panel` | Open Rule-based Data Import, which is not on the bar, and then Visualization from More | The page opens with More still open and is not added to the bar; Visualization's panel takes over the side panel |
| `test_search_more_panel` | Search by title, clear, search by description, search for nothing | Only the match is listed, clearing restores the list in order, and no match shows the message |
| `test_reset_restores_default_activities` | Change the bar, click Reset and cancel, then Reset and confirm | Cancel keeps the changes; confirming restores the default bar |
| `test_bar_is_saved_per_user` | Hide Libraries as one user, register a second, log the first back in | The second user has the default bar; the first still has Libraries hidden |
| `test_toggle_and_close_side_panel` | Click Tools twice, switch to Visualization, reload, close from the header | The panel toggles and swaps, the open panel survives a reload, and a closed one stays closed |
| `test_workflow_editor_bar_is_separate` | Hide Libraries, open the workflow editor, hide Changes there and reset the editor's bar | The editor lists its own activities, and resetting its bar leaves Libraries hidden on the analysis bar |
| `test_activity_with_panel_and_page` | Click History Multiview, go to another page, click it again, and again | The first click opens panel and page, the second brings the page back and keeps the panel, the third closes the panel and stays on the page |
| `test_anonymous_bar` | Load Galaxy logged out, then register | Six named activities show, and the logged-in ones, Admin and More don't; the logged-in ones appear after registering, still without Admin |
| `test_history_graphs_panel` | Open History Graphs and click one of two new histories | No card is marked until one is chosen; then that card is marked, the other is not, and the graph route is open |
| `test_keyboard_activation` | Press Enter on Tools twice, then on Libraries | Enter toggles a panel activity and opens a page activity |
| `test_collapse_and_expand_history_panel` | Tab to the collapse button, click it, click the expand button | The history panel goes and comes back showing the same history name |
| `test_resize_left_panel_with_keyboard` | Right arrow twice and left arrow once on the drag handle, then reload | Each press moves the edge by the same step, and the width survives a reload |
| `test_hide_panels_and_masthead` | Load About with both parameters, then with each alone | Each parameter hides its own part and nothing else |
| `test_logged_out_and_home_logo` | Open About logged out and click the logo | Login and Register, no user menu, and the logo goes home |
| `test_logged_in` | Register, open the user menu, click Preferences | The user's name, no Login or Register, and the preferences page |
| `test_help_opens_about` | Click Help | The About page |
| `test_run_apply_rules_flatten_list_list_paired_from_menus` | Build the rules that flatten a `list:list:paired` from the rule builder's menus, and run Apply Rules | A `list:paired` with the two identifiers joined and the forward and reverse contents in place |

The last one is the only test outside the shell. The flatten tests already on `dev` paste their rules as JSON; this one builds them from the rule builder's menus, beside `test_run_apply_rules_nest_from_menus` from 🔀 #24773, which nests where this one flattens.

<details><summary>What the leading commits change for test authors</summary>

- **The Activity Bar has its own selectors.** `activity_bar.item(id=...)`, `active_item`, `more`, `close_panel`, `panel` and `panel_for(id=...)`, with `more_panel` and `history_graphs_panel` groups under it. The More panel's selectors start from the side panel its activity has open, so they can't match a row somewhere else on the page.
- **Helpers on `NavigatesGalaxy`.** `activity_bar_open_more`, `activity_bar_hide`, `activity_bar_show`, `activity_bar_click_reset`, `activity_bar_reset` and `activity_bar_more_listed_ids`.
- **`home_and_wait_for_user`** opens the root page and waits for the logged-in user's bar. Until the user loads, the bar, its open side panel and the panel widths are the defaults, so a test that reads or changes them too early sees the wrong state.
- **`wait_for_path(path)`** waits for the browser to be at a path of this Galaxy with no query string, for use after a click that navigates. `test_enter_runs_the_selected_result` moves onto it from an `endswith` on the URL.
- **`wait_for_loading_messages_to_clear`** waits until no "Loading ..." message is showing, so a screenshot shows a settled page.
- **Renames.** `history_panel_muli_operation_select_hid` becomes `history_panel_multi_operation_select_hid`, and the `preferences.activity` target becomes `activity_bar.more`.
- **`test_logout`** now waits for the logged-out masthead and checks the user menu is absent, through `masthead.user`, which `test_logged_in` shows matches a real element.
- **Removed.** Three targets: `masthead.username`, which matched nothing and only `test_logout` used, and `masthead.workflow` and `preferences.activity_expand`, which nothing used.

</details>

<details><summary>What the tests leave alone</summary>

- Dragging: reordering activities, dropping something onto the bar, and resizing a panel with the mouse. The resize test uses the arrow keys; the collapse test tabs to the button and clicks it.
- A second Reset in a row. On `dev`, a Reset that follows an earlier one in the same page load does not bring back an activity hidden in between; the reset test resets once, and this PR does not change that.
- The workflow editor test hides one activity and then resets the editor's bar. On `dev` the editor's Options panel closes when one of its activities is hidden or shown; the test's helper opens it again, and this PR does not change that.
- Activities and masthead items that need server configuration: interactive tools, notifications, a non-default `logo_url`, a server with registration turned off. The logged-out masthead test needs a Register button, as `test_registration_from_masthead` does.
- `test_keyboard_activation` puts focus on the item and presses Enter. It shows that Enter activates an activity, not that Tab reaches it.
- The other existing tests that could use the new helpers. Three were moved, in two files; the rest are as they were.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- `data-activity-id` and `data-description` reach the DOM on three components. No script, style or stock tour reads either value; only `navigation.yml` and one test helper do.
- `history_panel_muli_operation_select_hid` leaves `galaxy.selenium` and the `preferences.activity` target leaves `galaxy.navigation`; each ships as its own package. Neither has a user left in this repository, and a GitHub code search for the method turned up only copies of Galaxy.
- Three `navigation.yml` targets are removed. No test, helper or stock tour on this branch names them.
- The two tests in `test_upload_activity_collection.py` open the More panel through `activity_bar_open_more` and no longer wait for the Tools activity first; `test_enter_runs_the_selected_result` waits through `wait_for_path`. All three pass under both backends in the runs linked below.
- Pull request CI runs these tests under Playwright only. A manual run of the weekly Selenium job on the fork ([run](https://github.com/jmchilton/galaxy/actions/runs/53131774023)) had no failures (605 passed, 90 skipped), with these nineteen among the passes; the fork's Playwright run on the same commit ([run](https://github.com/jmchilton/galaxy/actions/runs/53131777537)) had none either (610 passed, 85 skipped).
- The tests that register a user are skipped when `GALAXY_TEST_SKIP_IF_REQUIRES_NEW_USER` is set, through `register()`, like the existing registration tests.

</details>

<details><summary>Risk Review Advice</summary>

The part worth a look is `home_and_wait_for_user` in `navigates_galaxy.py`: most of the new tests start from it, and it decides that the user's bar has loaded from the More button being visible. The attributes are on `ActivityBar.vue`, `ActivityBarHeader.vue` and `ActivitySettings.vue`; the one on `ActivityBar.vue` is set on `FlexPanel` and falls through to the panel's root element.

</details>

## Context

Follows the sibling test PRs 🔀 #25627 and 🔀 #25628, and adds the flatten test beside the nesting test from 🔀 #24773. Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), where the hide and show test, the logged-out masthead test and the flatten test were first written to cover what its `gxui` CLI drives; the CLI is not in this PR. Alternative kept on 🌿[selenium_activity_bar_tests_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_activity_bar_tests_alt_original_scope) - the extraction alone: the two renames and those three tests. Alternative kept on 🌿[selenium_activity_bar_tests_alt_first_expansion](https://github.com/jmchilton/galaxy/tree/selenium_activity_bar_tests_alt_first_expansion) - an earlier state with ten Activity Bar tests, the three masthead tests and the flatten test, before the tests of the History Graphs panel, keyboard activation, collapsing the history panel, resizing from the keyboard and the `hide_panels` and `hide_masthead` parameters. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? The user here is a developer with a failing test, and the waits name what they were waiting for, though three don't say what the page had instead.
  <details>

  - Steps in the More panel time out with a selector that contains the activity and the action, for example `.activity-settings-item[data-activity-id="libraries"] [data-description="hide activity"]` (`navigation.yml:125`).
  - `wait_for_path` reports "Timed out after N seconds waiting on the browser to be at [/about]" (`navigates_galaxy.py:402`). It doesn't give the URL the browser was at.
  - The width waits report the expected or previous width, not the current one (`test_panels.py:102` and `:113`).
  - The search waits report "the More panel to list the title match", without the ids expected or listed (`test_activity_bar.py:282`).
  - One check, `libraries.assert_absent_or_hidden()` (`test_activity_bar.py:105`), fails with a bare `AssertionError`. That is how the existing driver method works; the traceback gives the line.
  - When an errors directory is configured, the existing test framework also saves a screenshot and the DOM for each failure.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A, the branch adds and changes no unit tests, only browser tests.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A, every test covers behavior `dev` already has, and the client changes only add attributes for the tests to select on.
- [x] Are the comments free of excess archeology? Yes. The added comments and docstrings describe current behavior, not earlier versions of the code.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One test comment mentions a current product bug, to explain why the test doesn't reopen a panel itself.
  <details>

  - `test_activity_bar.py:186` says the workflow editor closes its Options panel when its activities change, so the reset that follows has to open it again. The test doesn't assert that the panel closes, so it still passes if that is fixed, but the comment would then be out of date.

  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_activity_bar_tests/pr_checklist/). Run via Claude Opus 5.6 (claude-opus-5-6) at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as implemented: no third expansion and no contraction.</summary>

The scope is three tests and two renames extracted from `galaxy_ui_driver` plus two expansions: nineteen tests, the selectors and helpers they need, and the inert attributes. Before the branch the Activity Bar had no browser test of its own; it now has one per user-visible behavior that can be tested without a drag or server configuration. Four further candidates were weighed and left out as thin or as repeats, among them the Recent Exports page's route and resizing the history panel from the keyboard. The report lists four ways to split the commits (by area, infrastructure first, the flatten test apart, along the expansions) and recommends none.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_activity_bar_tests/scope_evaluation/). Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Eight points and no structural problem in the final round; six were applied.</summary>

One `home_and_wait_for_user` on `NavigatesGalaxy` replaced three spellings of the same wait. The resize test reads the rendered width, not a regex over the style attribute. The History Graphs selectors are scoped by the panel's `data-activity-id`, like the More panel's. A width helper that took a predicate and a label became two plain helpers, and two names were made consistent. Not acted on: `test_keyboard_activation` repeats a few toggle lines of `test_toggle_and_close_side_panel`, which the review itself said to leave at two uses.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_activity_bar_tests/thermo_nuclear_review/). Run via Fable 5.2 at default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Eighteen of the nineteen new tests were each shown to fail under a temporary change to the client; the flatten test and the <code>test_logout</code> change are argued, not mutated.</summary>

Each mutation was one edit under `client/src`, run under Playwright and reverted. Examples: with nothing synced to local storage the hide and show test fails; with the storage key missing the user, the per-user test fails; with `hide_masthead` read in place of `hide_panels`, the URL parameter test fails on the load with one parameter; with the panel at a fixed width, the resize test fails. The flatten test runs on the server and reads its output through the API, where leaving out the concatenation or either mapping changes one of three assertions. `test_logout` has no clean mutation, because the logout helper fails first. Nothing vacuous was found: every absence check follows a wait on something rendered in the same pass or has a positive control later in the test.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_activity_bar_tests/test_challenges_debrief/). Run via Fable 5.2 (claude-fable-5-2) at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Seven findings in the final round; four fixed, one already how the suite works, two declined.</summary>

Fixed: the History Graphs test gained the new-history guard and an assertion that no card is marked before one is picked; the search test tolerates a row that arrives after an asynchronous permission check; `hide_panels` and `hide_masthead` are each loaded alone as well as together. Already how the suite works: the logged-out masthead test needs a server with registration on. Declined: a non-default `logo_url`, which is left to integration tests, and a marker for the user's bar having loaded, which would be more than an inert attribute.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_activity_bar_tests/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring of the base branch was performed: the history already has renames, then selectors and helpers, then existing tests, then one test per commit.</summary>

Every commit stands on its own: the helpers and selectors each test uses exist at that commit. Three test commits add selectors, each with its first user. The client changes are the attributes and one comment, all in the selectors commit, so there is no product refactoring to extract. The first six commits could go up on their own without reordering.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_activity_bar_tests/baseline_refactor/). Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
