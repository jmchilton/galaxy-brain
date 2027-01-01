Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

**Recommendation: keep as implemented.** No third expansion, and no contraction. The branch is at the right size for one PR, and what is still untested next to it is either low in value, a repeat of something the branch already pins, or excluded by a standing constraint.

This is the third evaluation. [The first](earlier_drafts/1/scope_evaluation.md) defined scopes A to E and [the second](earlier_drafts/2/scope_evaluation.md) F to H; both recommended expanding and both expansions were taken. Read at `9ede342c503`: 25 commits on `dev`, 16 files, 603 added and 31 removed lines, 19 new tests (Activity Bar 12, panels 3, masthead 3, Apply Rules 1). Coverage claims come from grep over `lib/galaxy_test/selenium`, `test/integration_selenium`, `lib/galaxy/selenium` and the client's Vitest files. Nothing was run in a browser.

Why stop here:

- **The valuable gaps are closed.** Before the branch the Activity Bar had no browser test of its own. It now has one per user-visible behavior that can be tested without a drag or server config, and the panels and masthead around it have the same.
- **The size matches its siblings.** `selenium_tool_form_tests` adds 440 lines and `selenium_interactive_tool_tests` 903; this branch adds 603. It reads commit by commit, and 19 of the 25 commits are one test each with a median of about 25 lines.
- **What remains is thin.** The three candidates that pass every constraint (Scope I below) would add about 40 lines and pin nothing a reviewer would miss.
- **The permission to expand had a condition**, that the branch stay mostly new, valuable tests. A third round would be the first to add tests mainly because there is room for them.

## Possible Decompositions

About 600 added lines. The history is ordered renames, selectors and helpers, existing tests, then one test per commit, so each option is a cut between commits with no rewriting.

**Option 1, by area (four PRs):**

1. **Activity Bar**: commits 1 to 5 (two renames, selectors and helpers, `wait_for_path`, two existing tests moved onto the helpers) and the twelve tests in `test_activity_bar.py`. About 415 lines.
2. **Panels**: the three tests in `test_panels.py` with their three selectors. About 110 lines. Needs `home_and_wait_for_user` and the `activity_bar` selectors from piece 1, so it lands after it.
3. **Masthead**: the `test_logout` fix with the dead selectors, and the three tests in `test_masthead.py`. About 45 lines. Needs `wait_for_path` from piece 1, and the `about` selector, which the `hide_panels` commit adds today; that selector would move into the Help test's commit.
4. **Apply Rules**: the flatten test alone, 36 lines. Depends on nothing else and is the only commit in `test_tool_form.py`.

**Option 2, infrastructure first (two PRs):**

1. Commits 1 to 6: renames, selectors, helpers, the two converted tests and the `test_logout` fix. About 110 lines, no new test, reviewable as refactoring.
2. The nineteen tests. About 490 lines.

**Option 3, one PR with the flatten test split off:** everything about the application shell together (about 565 lines), the flatten test on its own.

**Option 4, along the expansions (three PRs):** the alt branches already hold the earlier states, so the branch can go up as the original extraction (`_alt_original_scope`, six commits), then the first expansion, then the second. This follows how the work was done, not how it reads, and the original scope's hide-and-show test uses a selector the later state replaces.

## Scope A: as implemented (recommended)

Nineteen tests: twelve of the Activity Bar (hide and show, a default-hidden activity, opening from More, search, Reset, a bar per user, side panel toggling and reload, the editor's own bar, panel-and-page activities, the anonymous bar, History Graphs, keyboard activation), three of the panels (history panel collapse, keyboard resize with persistence, `hide_panels` and `hide_masthead`), three of the masthead, and the Apply Rules flatten. Plus helpers, selectors, inert attributes and the `test_logout` fix.

| Pros | Cons |
| --- | --- |
| Every test is one behavior with no earlier browser coverage, each shown to fail under a mutation or by reasoning | The PR title has to cover four areas; the flatten test is the odd one out |
| Merges with both siblings with no conflict (`git merge-tree` against the local `jmchilton` refs: 0 and 0) | 600 lines is a real review, though test-only and cut into small commits |
| Sized between its two siblings | |
| Decomposes cleanly in four ways if John or a reviewer wants it smaller | |

## Scope I: third expansion (not recommended)

The candidates that survive every constraint: no config, no drag, not a sibling's area, not a recorded bug.

| Pros | Cons |
| --- | --- |
| Each is cheap and low in flake risk | None is clearly valuable; see the table |
| I1 touches a route no browser test opens | Takes the branch past the point where each test earns its review time |
| | Another round of mutation checks and two-backend runs on a host short of memory, for about 40 lines |

| # | Behavior | Covered today? | Why not |
| --- | --- | --- | --- |
| I1 | **Recent Exports & Downloads opens `/downloads`.** Click the activity, check the route and the active item. | No browser test mentions `recent-downloads` or `/downloads` except this branch's anonymous id list. `router.test.js` covers the route. | The page's content needs an export to exist, so the test could only pin the route. `test_show_activity_hidden_by_default` and `test_keyboard_activation` already pin "a page activity routes and becomes active" for two activities; a third id adds little. The page deserves a test with a real export, in its own branch. |
| I2 | **Resizing the history panel from the keyboard.** The right handle mirrors the left, and its width is stored separately. | No. Only `test_panels.py` sends arrow keys to a handle. | Same `DraggableSeparator` and `FlexPanel` code as `test_resize_left_panel_with_keyboard`; only the direction and the storage key differ. |
| I3 | **Upload and Tools cannot be hidden.** The More panel lists only optional activities. | `ActivitySettings.test.js` counts the optional activities listed. No browser test. | A filter on a static list, already unit tested. At most one assertion in `test_search_more_panel`, not a test. |
| I4 | **Each default page activity opens its page** (second evaluation's G2). | In use: Workflows, Histories, Datasets, Pages, Libraries and Invocations are clicked by navigation helpers with many callers. | Nothing would be new except Recent downloads, which is I1. |

## Scope H: contract by moving the flatten test out (not recommended)

Drop `test_run_apply_rules_flatten_list_list_paired_from_menus`, into its own PR or into `selenium_tool_form_tests`.

| Pros | Cons |
| --- | --- |
| The branch becomes purely the application shell | It is one of the four commits the extraction was asked for |
| Removes the only hunk in `test_tool_form.py`, the tool-form sibling's busiest file | It is the last commit, depends on nothing, and merges cleanly with the sibling, so a reviewer's request to split it costs one `git reset` |
| | 36 lines is too small to review alone, and the sibling is about the tool form and favorites, not the rule builder |

## Scope J: contract to the Activity Bar (not recommended)

Keep commits 1 to 5 and `test_activity_bar.py`; move the panels and masthead tests to a second branch.

| Pros | Cons |
| --- | --- |
| About 415 lines with one subject | Two branches to harden, push and shepherd for tests that already pass together |
| | The masthead and panels pieces depend on this one's helpers, so they would queue behind it |
| | The areas are one screen: the bar, the panels beside it and the masthead above it. Reviewed together they read as "the application shell" |

This is Option 1 of the decompositions. It stays available at PR time without any work now.

## Candidates checked and rejected again

The second evaluation's table still holds; nothing in it has changed state. In short:

| Candidate | Why not |
| --- | --- |
| Notifications, GalaxyAI, user-defined tools activities | Config-gated; covered by `test_notification_sse.py`, `test_galaxyai.py`, `test_custom_tools.py` |
| Interactive Tools activity and panel; tool panel and its views | The siblings' areas |
| Brand, logo link, no Register, `single_user` masthead | Need a custom Galaxy config; a good small integration branch of its own |
| Drag reorder, pointer-drag resize | Drags |
| Dropping on the bar, a second Reset, the editor's Options panel closing | Recorded product bugs |
| Invocations panel, Multiview panel, Visualizations panel contents | Covered in use (`invocation_open_latest`, `test_history_multi_view.py`, `navigate_to_saved_visualizations`) |
| The history graph view itself | A feature area of its own, past the panel this branch stops at |
| Window manager, command palette, quota meter | `test_window_manager.py`, `test_command_palette.py`, `test_history_storage.py` |
| Activity tooltips; upload progress indicator | Hover popovers and a transient state: both flake sources |
| Collapsed history panel across a reload | The state is a component `ref`, not stored; nothing to pin |
| More rule builder tests | Best covered of the areas already; slow, job-running tests |
| Phone layout of the shell | Open PR #25498 is changing it |

<details>
<summary>Details</summary>

- **Line counts.** `git diff --shortstat origin/dev...HEAD` gives 603 insertions and 31 deletions; 487 of the insertions are under `lib/galaxy_test`, 64 under `lib/galaxy/selenium`, 41 in `navigation.yml`, and 11 in three Vue files (attributes and one comment).
- **Test count.** The index says nineteen and this head has nineteen: twelve in `test_activity_bar.py` (eleven in `TestActivityBar`, one in `TestAnonymousActivityBar`), three each in `test_panels.py` and `test_masthead.py`, one in `test_tool_form.py`. `test_challenges_debrief.md` says 20; it counts the changed `test_logout`.
- **Sibling sizes** were read from the local `jmchilton/selenium_tool_form_tests` (`0fca66147da`) and `jmchilton/selenium_interactive_tool_tests` (`1f665297e92`) refs against `origin/dev`, without a fetch.
- **If a reviewer asks for less**, the order to give ground is: the flatten test (Scope H), then the masthead tests, then `test_panels.py`. Each is a suffix or a contiguous run of commits.
- **Follow-ups worth a record, outside this branch:** an integration class for the config-dependent masthead (one server start covers brand, logo link, no Register and `single_user`); a browser test of the Recent Exports & Downloads page with a real export; the history graph view.

</details>
