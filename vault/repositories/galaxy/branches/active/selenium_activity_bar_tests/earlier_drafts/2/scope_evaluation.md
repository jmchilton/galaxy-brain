Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

**Recommendation: expand, modestly, one more time.** Add four tests of the shell around the Activity Bar (Scope F) and two lines to an existing test. Keep the Apply Rules flatten test where it is. Don't take the config-dependent masthead, the drags, or anything in the two siblings' areas.

The additions, in the order I'd take them:

1. **History Graphs panel opens a history's graph** (`test_activity_bar.py`).
2. **Collapsing and re-opening the history panel** (new `test_panels.py`).
3. **Resizing the side panel from the keyboard, and the width surviving a reload** (`test_panels.py`).
4. **`hide_panels` and `hide_masthead` in the URL** (`test_panels.py`).
5. **Extend `test_toggle_and_close_side_panel`**: reload while the Visualization panel is open and check it is still open, before closing it.

Optional, only if the four land cleanly: keyboard activation of an activity, and one test that every default page activity opens its page (Scope G).

This is the second evaluation; [the first](earlier_drafts/1/scope_evaluation.md) defined scopes A to E. The branch head was `7bab01624a2` (20 commits, 394 added lines, 14 new tests) when read, with another agent still folding in naming fixes. Coverage claims below come from grep over `lib/galaxy_test/selenium`, `test/integration_selenium`, `lib/galaxy/selenium` and `config/plugins/tours`. Nothing was run in a browser.

## Possible Decompositions

About 400 added lines. The commits are already ordered so these cut cleanly.

**Option 1, by area (three PRs):**

1. **Activity Bar**: the two renames, the selector and helper commits, `wait_for_path`, the two existing tests moved onto the helpers, and the ten tests in `test_activity_bar.py`. Scope F1 joins this piece; F2 to F4 join it as `test_panels.py` or follow as their own small PR.
2. **Masthead**: the `test_logout` fix with the three dead selectors, and the three masthead tests. It needs `wait_for_path` from piece 1, so it lands second or carries that one commit.
3. **Apply Rules**: the flatten test alone. It depends on nothing else in the branch and is the only commit touching `test_tool_form.py`.

**Option 2, infrastructure first (two PRs):**

1. Renames, selectors, helpers, `wait_for_path`, the two converted tests and the `test_logout` fix: no new test, all reviewable as refactoring.
2. All new tests.

**Option 3, one PR with the flatten test split off:** everything about the shell together, the flatten test on its own or handed to `selenium_tool_form_tests`.

## Scope A: as implemented

Fourteen tests: ten of the Activity Bar (hide and show, default-hidden activity, opening from More, search, Reset, per-user bar, side panel toggling, the editor's own bar, panel-and-page activities, the anonymous bar), three of the masthead, one Apply Rules flatten. Plus helpers, selectors, and a fix to a vacuous `test_logout` assertion.

| Pros | Cons |
| --- | --- |
| Done, passing on both backends, mutation-checked | John allowed a second and third expansion; there is cheap untested behavior next door |
| Merges cleanly with both siblings | Nothing covers the other half of the shell: the history panel's collapse, panel widths, the URL switches that hide the shell |
| Every test is one behavior | History Graphs, a default activity new in 26.2, has no browser test at all |

## Scope F: the shell around the bar (recommended)

Four tests and one extension. None needs server config, a job, or a mouse drag. None needs a product change: every selector exists already or can be written against existing classes and ids.

| Pros | Cons |
| --- | --- |
| Each behavior has no browser test today | F2 depends on a button that is zero-width until hover or focus; needs care (see details) |
| All keyboard, click and URL driven, so equally reliable on Selenium and Playwright | F1 is the first browser test to touch History Graphs; it must stop at the panel and the route |
| Uses `press(..., element=)` and `hover_over`, both already on `dev`; no change to `has_driver.py`, which the tool-form sibling edits | Three of the four fit better in a new `test_panels.py` than in `test_activity_bar.py`, so the branch's title widens to "application shell" |
| Adds about 80 to 100 lines; the branch stays tests and selectors only | |

| # | Behavior pinned | Covered today? | Value | Flake risk | Config |
| --- | --- | --- | --- | --- | --- |
| F1 | **History Graphs panel.** Clicking the activity opens its panel listing the user's histories; picking one goes to `/histories/<id>/graph`, keeps the panel open, highlights that history's card, and leaves the activity active. | No. No test mentions `historygraph` except the id list in this branch's `test_anonymous_bar`; nothing opens `/histories/*/graph`. Vitest covers the graph view, not `HistoryGraphPanel.vue`. | High: only browser coverage of a new default activity | Low. Histories come from the API; no jobs. Assert the route and the panel, not the graph canvas | None |
| F2 | **History panel collapse.** The right panel's "Close panel" button hides the history and leaves a "History" button; that button brings the panel back with the current history in it. | No. `_.right_panel_collapse` and `_.left_panel_collapse` exist in `navigation.yml` with no caller. `test_workflow_editor.py::test_basics` only hovers `left_panel_drag`. | Medium-high: basic shell control, used constantly on small screens | Medium-low if the button is reached by focus or by the hover precedent; medium if clicked blind | None |
| F3 | **Keyboard resize and persistence.** With the side panel's drag handle focused, Arrow Right twice widens the panel by 100px and Arrow Left narrows it; the width survives a reload. Same for the history panel's handle if cheap. | No. No test reads a panel width or sends keys to a handle. No Vitest for `FlexPanel.vue` or `DraggableSeparator.vue`. | Medium: accessibility path plus two per-user stored values (`activity-store-side-panel-width-default`, `user-store-history-panel-width`) | Low. Keys, not a pointer drag. Read `--width` from the panel's style | None |
| F4 | **`?hide_panels=true` and `?hide_masthead=true`.** With both, the bar, the history panel and the masthead are absent and the center still renders; with neither, all three are there. | Barely. `test_window_manager.py::test_display_only_in_window` asserts the two strings appear in an iframe URL, not what they do. `App.test.ts` covers the masthead switch in Vitest; `usePanels` has none. | Medium: the window manager, "import from another Galaxy" and outside embedders depend on it | Low. Two page loads and presence checks | None |
| F5 | **Open panel survives a reload** (two lines in `test_toggle_and_close_side_panel`). The test already checks a *closed* panel survives; the stored value also has to restore an *open* non-default panel. | No | Low-medium, nearly free | Low | None |

<details>
<summary>Details</summary>

- **F1 selectors.** `HistoryGraphPanel.vue` is an `ActivityPanel` titled "History Graphs" around `HistoryScrollList`, the same list the Multiview panel uses. `history.multiview.history_card` (`[data-description="Select Histories"] #g-card-history-${history_id}` with `.g-card-selected`) is the pattern to copy; `ActivityPanel.vue` sets `data-description` to its title, so the panel is `[data-description="History Graphs"]`. Keep the test out of the graph view itself (nodes, tabs, report): that is a feature area of its own and deserves its own branch.
- **F1 is not a sibling's.** The merged history PR (#25628) and the two open siblings don't touch History Graphs.
- **F2 mechanics.** `FlexPanel.vue` renders `.collapse-button.open.right` at width 0 until it is hovered, focused, or its drag handle has been hovered for 600 ms (`show` class). Focus is the reliable route: `focusin` on the button sets the same state. Fall back to `hover_over(_.right_panel_drag)` then wait for `.collapse-button.right.show`, the pattern at `test_workflow_editor.py:112`. The closed state shows `.history-expand-button` (needs a `navigation.yml` entry; the class exists). The collapsed state is a component `ref`, not stored, so do not assert it across a reload. If a user would expect it to persist, that is a product question to record, not to test around.
- **F3 mechanics.** `DraggableSeparator.vue` handles `keydown.left` and `keydown.right` with a 50px step, clamped to `minWidth` 200 and `maxWidth` 800. `press(Key.ARROW_RIGHT, element=handle)` exists on `dev` in both backends. The left handle moves right to widen; the right panel's handle is mirrored, so check the direction before asserting it. Reading `--width` from the `.flex-panel` style attribute avoids layout rounding.
- **F4 placement.** Use a route with center content that does not itself redirect, for example `about?hide_panels=true&hide_masthead=true`, and assert on `components.about._`, `masthead._`, `activity_bar.more` and the history panel.
- **File.** F2 to F4 are not about the Activity Bar. A new `lib/galaxy_test/selenium/test_panels.py` (or `test_application_shell.py`) keeps `test_activity_bar.py` coherent and touches no file either sibling edits. New `navigation.yml` entries go under `_` and `activity_bar`, away from the siblings' hunks.
- **Commit order.** Selector additions fold into the existing selectors commit or sit just before their test; one test per commit, after `test_activity_with_panel_and_page` and before the masthead tests.

</details>

## Scope G: keyboard activation and page activities (optional, after F)

Two small tests in `test_activity_bar.py`.

| Pros | Cons |
| --- | --- |
| Cheap, no config, no drag | Lower value: most of it is covered implicitly by navigation helpers |
| G1 is the only accessibility check of the bar beyond the axe scan | G2 overlaps `test_show_activity_hidden_by_default`, which already pins route plus active state for one activity |

| # | Behavior pinned | Covered today? | Value | Flake risk | Config |
| --- | --- | --- | --- | --- | --- |
| G1 | **Keyboard activation.** With the Tools activity focused, Enter closes and re-opens its panel; with Libraries focused, Enter goes to `/libraries`. | No test sends a key to an activity | Medium-low | Low-medium: the items are `BLink`s without an href, so confirm Enter fires a click on both backends before committing to it | None |
| G2 | **Each default page activity opens its page.** Workflows, Histories, Datasets, Pages, Libraries and Recent Exports & Downloads each go to their route, become the one active item, and close the side panel. | Implicitly: helpers such as `navigate_to_histories_page` click most of them, none asserts the active item. Datasets and Recent downloads (`/downloads`) are never clicked from the bar | Low-medium | Low | None |

## Scope H: contract by moving the flatten test out (not recommended)

Drop `test_run_apply_rules_flatten_list_list_paired_from_menus` from this branch, into its own PR or into `selenium_tool_form_tests`.

| Pros | Cons |
| --- | --- |
| The branch becomes purely about the shell; the PR title gets simpler | It is part of the requested extraction; one 26-line test is too small to review alone |
| Removes this branch's only hunk in `test_tool_form.py`, the file the tool-form sibling changes most (about 200 lines) | The sibling is about filling the tool form and favorites, not the rule builder; it fits there no better |
| | It is already the last commit, depends on nothing, and `git merge-tree` against the sibling is clean, so it can be split off at PR time for free |

Keep it. It is listed as its own piece in the decompositions above, which is where that call belongs.

## Candidates checked and rejected

| Candidate | Why not |
| --- | --- |
| Notifications activity and bell | Needs `enable_notification_system`; covered by `test_notification_sse.py::test_notification_appears_via_sse` and `::test_notification_bell_updates_via_sse` |
| Interactive Tools activity and panel | Belongs to `selenium_interactive_tool_tests` (`test_interactive_tools_panel.py`, including `test_interactive_tools_activity_counts_tools`) |
| Invocations panel from the bar | Covered in use: `invocation_open_latest` opens the panel and picks the newest run, with seven call sites; `test_invocation_grid.py` covers the list behind the panel's footer. Merged workflows PR #25627 owns the area |
| Tool panel's panel-view switcher | `test_edam_tool_panel_views.py::test_basic_navigation`; the tool panel is the tool-form sibling's area (`test_tool_panel_search.py`) |
| Masthead quota meter | Default case covered in use by `navigate_to_storage_dashboard` (`test_history_storage.py`); quota cases by `test_storage_source_quota_warnings.py` and `test_quota_meter_sse.py`, both integration |
| Masthead user menu entries | This branch's `test_masthead_logged_in`; `test_sign_out.py::test_sign_out` |
| Window manager toggle | `test_window_manager.py::test_toggle_window_manager`, `test_window_manager_persistence.py` |
| Command palette | `test_command_palette.py` (seven tests, including the masthead button and the shortcut) |
| Collapsed side panel across reloads | This branch's `test_toggle_and_close_side_panel`; F5 adds the open case |
| Upload activity's progress indicator | Transient by nature: it exists only while an upload is in flight, so a test has to race it. Upload belongs to merged PR #25628 |
| Admin activity | Presence and panel are exercised by every `admin_open` caller (`test_admin_app.py`); absence for a regular user is in `test_anonymous_bar` |
| GalaxyAI and user-defined tools activities | Config-gated; `test_galaxyai.py` and `test_custom_tools.py` |
| Activity tooltips on hover | Low value, hover popovers are a known flake source |
| Dropping on the bar, a second Reset | Recorded product bugs; no test until fixed |
| Drag reorder, pointer-drag resize | Native and Sortable drags are unreliable across the two backends; F3 covers resize without a drag |
| Brand, logo link, no Register, `single_user` masthead | Needs a custom Galaxy config. One integration class could cover all of them with a single server start; a good separate small branch, not this one |
| More rule builder tests | Best covered of the three areas already; slow, job-running tests |
| Workflow editor's bar beyond `test_workflow_editor_bar_is_separate` | Lives in `test_workflow_editor.py`, which the tool-form sibling edits |
| Phone layout of the shell | Open PR #25498 is changing it |
