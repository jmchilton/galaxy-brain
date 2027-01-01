# Scope evaluation: selenium_activity_bar_tests

Run via Fable 5.2 (claude-fable-5-2) at low effort.

**Recommendation: expand.** Take Scope B (seven more Activity Bar tests in `test_activity_bar.py`) plus Scope C (logged-in masthead, Help, and the dead masthead selectors). Take Scope D (the workflow editor's bar, drops onto the bar, drag reorder) as the second expansion if B and C harden cleanly. Don't expand into the rule builder beyond one helper commit (Scope E); it is the best covered of the three areas.

As implemented, the branch adds three tests and two renames, 92 added lines. The Activity Bar has one E2E test after this branch (hide and show), and everything else about it is covered only by Vitest or not at all. That is where the valuable untested behavior is.

Everything below was checked by grep against `lib/galaxy_test/selenium`, `test/integration_selenium`, `client/src/**/*.test.*` and `config/plugins/tours` in the worktree. Nothing here was run in a browser.

## Possible Decompositions

The branch is about 105 changed lines, so only just over the bar.

1. **Renames** (`history_panel_multi_operation_select_hid`, `activity_bar.more`): no behavior, could land first on their own.
2. **Activity Bar**: the More panel selectors commit and `test_hide_and_show_activity`. Scope B and D tests would join this piece.
3. **Masthead**: `test_masthead_logged_out_and_home_logo`. Scope C would join it.
4. **Apply Rules**: `test_run_apply_rules_flatten_list_list_paired_from_menus`. It is the only piece touching `test_tool_form.py`, which `selenium_tool_form_tests` also edits.

After the expansion, pieces 2 and 3 are the natural PRs, with 1 folded into 2 and 4 either alone or folded into 3.

## Scope A: as implemented

Three tests (hide and show an activity, logged-out masthead with logo home, flatten `list:list:paired` from the rule builder menus), the More panel star selectors, and two renames.

| Pros | Cons |
| --- | --- |
| Done, small, merges easily with both siblings | The requester asked for expansion; this is a thin PR for the review it costs |
| Each test is independent | Leaves the Activity Bar with one E2E test; Reset, search, persistence per user, anonymous and panel toggling stay untested |
| | Leaves a vacuous assertion in `test_logout` (see C1) |

## Scope B: Activity Bar core (recommended, first expansion)

Seven tests in `test_activity_bar.py` against the default bar, using the `data-activity-id` selectors this branch already adds. They need at most inert attributes: a `data-description` on the header badge, on the More panel's open button and search input, and on the "no matching activities" alert.

| Pros | Cons |
| --- | --- |
| All seven are user flows with no E2E coverage today | Seven tests share one small panel; keep each to one behavior so they don't overlap |
| Cheap: no jobs, no uploads, no config; each test is a few clicks | B2 needs two users and a logout, so it is the slowest |
| Reuse `confirm_dialog` and `_.active_nav_item` components that already exist | B7 touches `.activity-bar-header-badge`, which five stock tours preclick; add to it, don't rename it |
| All use ids and data attributes, so desktop runs don't depend on layout | |

Ranked candidates:

| # | Behavior pinned | Implemented by | Why untested today |
| --- | --- | --- | --- |
| B1 | **Reset restores the default bar.** Hide Libraries and show Rule-based import, click Reset, cancel: nothing changes. Reset again and confirm: Libraries is back, Rules is gone. | `SettingsPanel.vue` `confirmRestore`, `activityStore.restore` | No E2E hit for `restore factory settings`. Vitest covers the store's sync only, not the button or the confirm. |
| B2 | **The bar is saved per user.** User A hides Libraries and logs out; a new user B sees Libraries; A logs back in and it is still hidden. | `useUserLocalStorage` keyed by hashed user id; `activityStore` `sync` on user change | No E2E. The extracted test covers reload for one user only. Vitest never changes user. |
| B3 | **Searching the More panel.** A title match and a description match each narrow the list; nonsense shows "No matching activities found."; clearing restores the list. | `ActivitySettings.vue` `filteredActivities`, `DelayedInput` in `SettingsPanel.vue` | No E2E hit for the search or the message. Vitest ("filter activities by title and description") skips the delayed input and the empty state. Still E2E value. |
| B4 | **Showing a default-hidden activity.** Rule-based import (`rules`, `visible: false`) is absent from the bar; its star adds `#activity-rules`; clicking it opens `/rules` and marks it active. | `activitySetup.ts` defaults, `ActivityBar.vue` `isInBar` and `isActiveRoute` | No E2E hit for the `rules` activity or `/rules`. |
| B5 | **Opening an activity from the More panel without pinning it.** Clicking a hidden route activity's row goes to its route and leaves the bar unchanged; clicking a panel activity's row (Visualizations) swaps the side panel from More to that panel. | `ActivitySettings.vue` `executeActivity` | `test_upload_activity_collection` opens More, then clicks the bar's own Upload item, not a row. No Vitest for `executeActivity`. |
| B6 | **The anonymous bar.** Logged out, only `anonymous: true` activities show (Upload, Tools, Workflows, Visualizations, Histories, Pages); Libraries, Datasets, Invocations and Multiview are absent, and so are More, Notifications and Admin. Fold in: a regular user has More but no Admin. | `ActivityBar.vue` `isInBar`, `<BNav v-if="!isAnonymous">` | No E2E. `test_anon_history.py` looks only at the history. Vitest checks hidden list items, not the anonymous case. |
| B7 | **Toggling and closing the side panel.** Clicking the active Tools activity collapses the panel and clicking again reopens it; another panel activity swaps the panel; the header badge ("Close panel") closes it, and it stays closed after a reload. | `ActivityBar.vue` `toggleSidebar`, `ActivityBarHeader.vue`, `activityStore` `toggledSideBar` | Tests click activities to reach panels but none asserts collapse, the badge, or persistence. Tours preclick the badge with no assertion. Store Vitest covers `ensureSideBarOpen` only. |

<details>
<summary>Details</summary>

- B1 and B4 both use `rules`; B4 could be folded into B1, but one test per commit reads better with them apart.
- B7: `.activity-bar-header-badge` is in `core.windows.yaml`, `core.visualizations.yaml`, `core.deferred.yaml`, `core.galaxy_ui.yaml` and `core.history.yaml`. Add a `data-description` and an `activity_bar.header` navigation entry; leave the class.
- B6: "closed" and "tools" defaults for an anonymous user come from the same store; check what the side panel shows for anonymous before asserting on it.
- Against #25498 (phone layout): the compact shell applies below 768px only, so desktop-width tests are unaffected in behavior. B6 and B7 are the two to watch if that PR changes DOM at desktop width (it adds a pinned History button and overlay panels in the compact shell); I read the review notes, not the PR's diff of `ActivityBar.vue`. Selecting by id and data attribute, as proposed, is the protection.
- `interactivetools` in the bar belongs to `selenium_interactive_tool_tests` (`test_interactive_tools_activity_counts_tools`); none of B1-B7 touch it. Notifications is covered by `test_notification_sse.py`.

</details>

## Scope C: masthead, logged in (recommended, with B)

Three small commits next to the extracted masthead test.

| Pros | Cons |
| --- | --- |
| C1 removes a vacuous assertion and dead selectors: a test infrastructure fix | C3 and C4 need `integration_selenium` and a Galaxy config, so each costs a server start |
| C1 and C2 are a few lines each | Masthead is small; returns diminish after C2 |

| # | Behavior pinned | Implemented by | Why untested today |
| --- | --- | --- | --- |
| C1 | **Logged-in masthead.** The user menu shows the username, Login and Register are absent, the menu lists Preferences and Sign Out, and Preferences opens `/user`. Fix `test_logout`: it asserts `masthead.username` is absent, but that xpath ("Signed in as") matches nothing in the client (the string survives only in locale files), so the assertion always passes. Drop the dead `masthead.username` and `masthead.workflow`, and the unused `preferences.activity_expand` (a duplicate of `invocations.activity_expand`). | `Masthead.vue`, `MastheadDropdown.vue` | `logout()` and `navigate_to_user_preferences()` click through the menu, but nothing asserts the username or the menu's entries. `Masthead.test.js` has no logged-in or logged-out case. |
| C2 | **Help opens About.** The masthead `?` item goes to `/about`. | `Masthead.vue` `#help` | `masthead.help` is used only as a tour target. |
| C3 | **No Register when accounts can't be created.** With `allow_local_account_creation: false`, the logged-out masthead shows Login and no Register. Integration test. | `useRegistrationTarget.ts`, `Masthead.vue` | No E2E mentions the option. Check whether `useRegistrationTarget` has its own Vitest before writing; E2E value remains either way. |
| C4 | **Brand and logo link from config.** `brand` text shows beside the logo and the logo's href follows `logo_url`. Integration test. | `Masthead.vue` props | No E2E or Vitest hit for `brand` or `logo_url`. Lowest value of the four. |

Not proposed: the anonymous quota meter (covered for the multi-source case by `test_storage_source_quota_warnings.py` and by 20 Vitest cases), Register through the masthead (`test_registration_from_masthead`, `test_user_activation.py`), the search button (`test_command_palette.py`), the window manager (`test_window_manager.py`).

## Scope D: other bars and dragging (second expansion)

The workflow editor's own bar, and the two drag behaviors of the default bar.

| Pros | Cons |
| --- | --- |
| D1 covers the scoped store, which no test at any level exercises across two bars | D2 and D3 are drags, the flakiest kind of E2E test here |
| D2 is the only way a user makes a custom activity; D2 also covers its delete button | D2 is probably Playwright only: Selenium's `drag_and_drop` doesn't dispatch `dragenter` (precedent at `test_tool_form.py:614`), and the bar converts the drop in `onDragEnter` |
| A real pointer drag helper exists (`has_driver.py`, `playwright_drag_item_above`) for D3 | D3 depends on bar geometry, so it is the candidate most exposed to #25498 |

| # | Behavior pinned | Implemented by | Why untested today |
| --- | --- | --- | --- |
| D1 | **The editor's bar is separate.** In the workflow editor, hide an optional activity (Download or Report) from its options panel: it leaves the editor's bar; back on the analysis page the default bar is unchanged, and hiding Libraries there changes nothing in the editor's bar. Reset in the editor restores the editor's defaults only. | `useActivityStore("workflow-editor")`, `Workflow/Editor/modules/activities.ts`, `overrideDefaultActivities` | Editor tests click editor activities but never open its options panel to hide one. `activities.test.ts` and the store tests use one scope. |
| D2 | **Dropping a dataset on the bar makes an activity.** Drag a history dataset onto the bar: an activity named after it appears, opens `/datasets/<id>/preview`, survives a reload, and its trash button in the More panel removes it. | `convertDropData`, `ActivityBar.vue` `onDragEnter`/`onDragOver`, `ActivitySettings.vue` `onRemove` | No E2E hit for `delete activity` or `dataset-` activities. Vitest covers "drag start" with a mocked event and "removable" on a stubbed activity. |
| D3 | **Reordering.** With More open, dragging Workflows above Tools reorders the bar and the order survives a reload; with More closed the same drag does nothing. | `vuedraggable` in `ActivityBar.vue` (`canDrag`, `DRAG_DELAY`), `activities` setter | No E2E. Vitest emits `update:modelValue` directly and never drags. |
| D4 | **Dropping a workflow on the bar** makes a run shortcut (`/workflows/run?id=`), absent for anonymous users. | `convertDropData` workflow branch | No E2E. I did not find where workflow cards set drag data, so confirm the drag source exists before writing this. |

<details>
<summary>Details</summary>

- D1 first: no drag, and it reuses the selectors from this branch. The rename commit already made `workflow_editor` helpers use `activity_bar.more`, so the options button is reachable.
- D2: `onDragLeave` removes the dragged activity when the pointer leaves the element it entered on. If a drop that crosses child elements loses the activity, that is a product bug to record, not fix.
- D3: `force-fallback` with a 50 ms delay means Sortable ignores synthetic HTML5 drag events; it needs real pointer moves with a pause after mouse down.

</details>

## Scope E: rule builder (not recommended beyond one helper)

Take `5005bb0ba73` ("Let rule_builder_set_source take the rules object") from the standing branch, and stop there.

| Pros | Cons |
| --- | --- |
| The helper commit has three test callers, so it isn't gxui-only, and it removes `json.dumps` at each | It edits `test_tool_form.py` and `test_workflow_editor.py`, which `selenium_tool_form_tests` also edits: take it only if `git merge-tree` stays clean |
| | Every `rule_builder_*` helper already has a test caller; menu-driven Apply Rules is covered by the nest test on dev and the flatten test here; uploads cover filters, regex and mappings |
| | More menu-driven tests would run jobs and wait on collections: slow tests for behavior that is mostly covered |

The other two commits left on the standing branch below gxui (`b3addd2449f` `edit_dataset_auto_detect_datatype`, `dcde7a44dd8` NavigatesGalaxy docstrings) aren't part of this group; leave them.

## Not taking from other groups

The standing branch's remaining test commits are all assigned: tool form (`1f6d19b671b`, `ceb90c10140`) and interactive tools (`fbb369bf97c`, `8e06fb292dc`) went to the two siblings. Nothing proposed above overlaps their tests. Both siblings add to `navigation.yml` and `navigates_galaxy.py`; new entries here should stay under the `activity_bar` and `masthead` sections.
