Run via Fable 5.2 (claude-fable-5-2) at default effort.

# Test challenges, round 3: selenium_activity_bar_tests

The branch adds no unit or API tests. It adds 20 E2E tests, changes one (`test_logout`) and swaps helpers in two others. This round followed the second scope expansion and the reviews of it. Four tests had assertions changed and each change was proved with a temporary client mutation under Playwright. The three masthead tests were mutated for the first time. No test was dropped or added. No mutation was committed.

The earlier round is in `earlier_drafts/2/test_challenges_debrief.md`. Its ten mutations still apply: those tests changed only in the name of the helper they call.

## Changed this round

These are the review findings applied before the challenge, and they are what the challenge then tested.

- **`test_history_graphs_panel`** now asserts that no card in the panel is marked before a history is picked (`activity_bar.history_graphs_panel.any_current_history_card`). It used to check only the card of a history it had just created, which could never be the marked one. The test also carries `@requires_new_history`, since it creates two histories through the API.
- **`test_hide_panels_and_masthead`** loads `about` three times: with both parameters, with `hide_panels` alone and with `hide_masthead` alone. The two single loads replace the plain `about` load and are each other's positive control.
- **`test_resize_left_panel_with_keyboard`** (was `test_resize_side_panel_with_keyboard`) reads the panel's rendered width with `value_of_css_property("width")`, not the `--width` variable in its `style` attribute. The direction of each step is an assertion in the test.
- **`test_search_more_panel`** no longer requires the list after clearing the search to equal the list read when More opened. `ActivitySettings.vue` filters by `canUseUnprivilegedTools`, which `unprivilegedToolStore` sets when a request resolves, so the `user-defined-tools` row can arrive in between. The test now waits for every id read earlier to be listed again, in the same order, and ignores additions.
- **`home_and_wait_for_user`** on `NavigatesGalaxy` replaces the two private copies and the inline spelling in `test_anonymous_bar`. `test_collapse_and_expand_history_panel` uses plain `home()`.

## Mutation results, this round

All under Playwright against this worktree's Vite. Each mutation was one edit under `client/src`, reverted with `git checkout` after its run.

| Mutation | Test | Result |
|---|---|---|
| `HistoryGraphPanel.vue`: `highlightId` falls back to `undefined` off the graph route, so the list marks the current history | `test_history_graphs_panel` | Failed at `any_current_history_card.assert_absent()`. The old assertion would have passed. |
| `usePanels.ts` reads `hide_masthead` | `test_hide_panels_and_masthead` | Failed at `activity_bar.assert_absent()` on the `hide_panels` load. The old test would have passed. |
| `App.vue` reads `hide_panels` for the masthead | `test_hide_panels_and_masthead` | Failed at `masthead.wait_for_visible()` on the `hide_panels` load. The old test would have passed. |
| `FlexPanel.vue`: `.flex-panel` has a fixed `width: 300px` in place of `var(--width)` | `test_resize_left_panel_with_keyboard` | Failed waiting for the width to change from 300px. The old test read `--width` and would have passed. |
| `DelayedInput.vue`: the clear button no longer empties the query | `test_search_more_panel` | Failed at the wait for every activity after the clear. |
| `Masthead.vue`: Help opens `/user` | `test_help_opens_about` | Failed at `wait_for_path("about")`. |
| `Masthead.vue`: the logo links to `/about` | `test_logged_out_and_home_logo` | Failed at `wait_for_path("")`. |
| `Masthead.vue`: Preferences opens `/about` | `test_logged_in` | Failed at `wait_for_path("user")`. |
| `Masthead.vue`: the user menu also renders for an anonymous user | `test_logout` | Not a clean result. The mutation broke registration, so the test failed at `assert self.is_logged_in()`, before the lines the branch changed. See below. |

`test_logout` has no cheap clean mutation. Its two changed lines run after `logout_if_needed()`, which already waits for the logged-out masthead, so any client change that keeps the user menu after logout also fails the helper first. What the change fixed is that the old selector (`masthead.username`) matched nothing and its absence always passed. The replacement, `masthead.user`, is shown to match a real element by `test_logged_in`, which reads the user's name from it.

The Apply Rules flatten test is server side and was not mutated. It runs the tool and reads the output through the API: the collection type must be `list:paired`, the one element identifier must be the two nested identifiers concatenated, and the two datasets must hold the forward and reverse contents under those names. Leaving out the concatenation, or either mapping, changes one of the three.

## Every new or changed test, and how it is known to fail

| Test | Fails without what it covers: how that is known |
|---|---|
| `test_hide_and_show_activity` | Mutation, round 2: nothing synced to local storage. |
| `test_show_activity_hidden_by_default` | Mutation, round 2: `isActiveRoute` always false. |
| `test_open_activity_from_more_panel` | Mutation, round 2: More panel's open no longer routes. |
| `test_search_more_panel` | Mutation, round 2: search ignores the description. Mutation, this round: clear does not empty the query. |
| `test_reset_restores_default_activities` | Mutation, round 2: `restore()` does nothing. |
| `test_bar_is_saved_per_user` | Mutation, round 2: storage key without the user hash. |
| `test_toggle_and_close_side_panel` | Mutation, round 2: `closeSideBar()` does nothing. Mutation, second expansion's implementer: `toggledSideBar` a plain ref (the reload check). |
| `test_workflow_editor_bar_is_separate` | Mutation, round 2: activities stored without the bar's scope. |
| `test_activity_with_panel_and_page` | Mutation, round 2: `toggleSidebar` guard removed. |
| `test_anonymous_bar` | Mutation, round 2: `isInBar` ignores anonymity. The registered half is the control for the ids asserted absent. |
| `test_history_graphs_panel` | Mutation, implementer: card opens the wrong route. Mutation, this round: current history marked off the graph route. |
| `test_keyboard_activation` | Mutation, implementer: `keydown.enter` prevented. |
| `test_collapse_and_expand_history_panel` | Mutation, implementer: `show` not set to false. Only a selector name changed since. |
| `test_resize_left_panel_with_keyboard` | Mutation, implementer: `onKeyRight` adds 0. Mutation, this round: width no longer follows `--width`. |
| `test_hide_panels_and_masthead` | Mutation, implementer: `showPanels` always true. Mutations, this round: each parameter read in the other's place. |
| `test_logged_out_and_home_logo` | Mutation, this round: logo link target. |
| `test_logged_in` | Mutation, this round: Preferences route. |
| `test_help_opens_about` | Mutation, this round: Help target. |
| `test_logout` (changed) | Reasoning, above. |
| `test_run_apply_rules_flatten_list_list_paired_from_menus` | Reasoning, above. |
| `test_command_palette` and `test_upload_activity_collection` tests (helper swap only) | No assertion changed. They fail if `activity_bar_open_more` or `wait_for_path` does not work. |

## Challenged and kept

- `test_keyboard_activation` puts focus on the item by script, so it proves that Enter activates an activity, not that Tab reaches it. Kept as scoped.
- `test_collapse_and_expand_history_panel` tabs from the drag handle to the collapse button. That depends on the order of two sibling elements in one FlexPanel template, which the comment now says.
- `test_logged_out_and_home_logo` waits for a Register button, so it needs a server that allows registration. No existing test guards for that: `test_registration_from_masthead` clicks the same button and is only skipped by `GALAXY_TEST_SKIP_IF_REQUIRES_NEW_USER`, through `register()`. Left as it is.
- Nothing vacuous was found. Every `assert_absent` follows a wait on something that renders in the same pass, or has a positive control later in the same test.

## External-server guards

- Users: `GalaxyTestSeleniumContext.register()` calls `using_requirement("new_user")` itself, so every test that registers is skipped under `GALAXY_TEST_SKIP_IF_REQUIRES_NEW_USER`. `test_registration.py` and `test_login.py` add no decorator, and neither do the branch's tests.
- Histories: `requires_new_history` is the convention (`managed_history` applies it, and `test_upload_activity.py` uses it directly). Most existing tests that call `dataset_populator.new_history` do not carry it. `test_history_graphs_panel` now does. The flatten test already had `managed_history`.
- Workflows: `galaxy_test/base/decorators.py` says new workflows, jobs and datasets are expected of these tests, so `test_workflow_editor_bar_is_separate` has no guard.

## Not done

- No Selenium run. It is the next step of the process.
- A non-default `logo_url`, a DOM marker for the user's bar being loaded, and a shared helper for the toggle lines in two tests were declined before this round.
- `doc/source/dev/writing_tests.md` was checked for its layer guidance only; the tests were held to the vault's E2E writing notes.

## Product bugs

None new. One cosmetic observation from the review stands, unfixed: `HistoryGraphPanel.vue` marks a card on any route with a `historyId` parameter, not only on the graph route its comment names.
