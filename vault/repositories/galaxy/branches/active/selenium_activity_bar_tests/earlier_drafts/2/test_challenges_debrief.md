Run via claude-fable-5-2 at unspecified effort.

# Test challenges: selenium_activity_bar_tests

The branch adds no unit or API tests, so the challenge was of its 13 E2E tests, one changed test and three helpers. All 13 tests were kept unchanged. One test was added. Ten of the Activity Bar tests were checked by temporary client mutations under Playwright; each failed at the assertion that covers the mutated behavior. No mutation was committed.

## Changed

- **Added `test_activity_with_panel_and_page`** (`b59457a0ebd`, "Test an activity that has both a side panel and a page", placed after the workflow editor bar test). History Multiview is one of two default activities with both a panel and a route (the other is Interactive Tools). `ActivityBar.vue`'s `toggleSidebar` has a guard for them: clicked away from its page, the activity brings the page back and keeps the panel; clicked on its page, it closes the panel. Nothing covered that guard. The test passed twice under Playwright and fails at the "keeps the panel" check when the guard is removed.

Commit shas after the reorder: the commits up to `d76042eaa96` are unchanged; the five after the new commit were rewritten with the same content (`6fc291ed12b`, `0ff0a88d15d`, `dced38febf5`, `9547e96486d`, `73bd2400ffe`).

## Challenged and kept

| Test | Verdict |
|---|---|
| `test_hide_and_show_activity` | Kept. After the reload, absence is a wait, and the `show` star proves the hidden state was loaded. |
| `test_show_activity_hidden_by_default` | Kept. Covers show, click, route and active state. The active check also proves the Tools panel closed. |
| `test_open_activity_from_more_panel` | Kept. Covers both branches of `executeActivity`. |
| `test_search_more_panel` | Kept. Title match, description match, clear and the empty state each have their own check. |
| `test_reset_restores_default_activities` | Kept. Does one reset only, so it stays clear of the known second-reset bug. |
| `test_bar_is_saved_per_user` | Kept. The second user's first check can pass on defaults for a few milliseconds, but the `hide` star check after it cannot. |
| `test_toggle_and_close_side_panel` | Kept. The checks after the reload are waits anchored on the More button, and the default state has the panel open, so they cannot pass before the stored state loads. |
| `test_workflow_editor_bar_is_separate` | Kept. |
| `test_anonymous_bar` | Kept. The registered half is the control for the ids asserted absent. |
| `test_masthead_*` (3) | Kept by reasoning. Each starts on a different path from the one it waits for, so a broken link fails `wait_for_path`. |
| `test_logout` (changed) | Kept. Waits for the logged-out masthead, then asserts the user menu is absent. |
| Apply Rules flatten test | Kept by reasoning. It runs the tool and asserts the output's type and identifiers through the API, so it cannot pass if a mapping was not set. |

Helpers: `activity_bar_open_more` uses `_ensure_panel_open`, as `open_toolbox` does; `activity_bar_more_listed_ids` retries during re-renders; `wait_for_path` is exact-match and documented as such. The remaining `current_url` checks in other test files carry query strings, so `wait_for_path` does not fit them. No `assert_absent` is used where an element could still be leaving.

No "Baseline tests" commit is needed: the branch refactors no product code.

## Mutation results

All under Playwright, against this worktree's Vite. Each mutation was a temporary edit under `client/src`, reverted with `git checkout` afterwards.

| Mutation | Test | Failed at |
|---|---|---|
| Search ignores the description | `test_search_more_panel` | line 77, the description match |
| `isActiveRoute` always false | `test_show_activity_hidden_by_default` | line 41, the active item |
| More panel's open no longer routes | `test_open_activity_from_more_panel` | line 52, `wait_for_path("rules")` |
| `restore()` does nothing | `test_reset_restores_default_activities` | line 106, libraries back after the confirmed reset |
| `closeSideBar()` does nothing | `test_toggle_and_close_side_panel` | line 153, panel closed |
| Storage key without the user hash | `test_bar_is_saved_per_user` | line 122, the second user sees libraries |
| `isInBar` ignores anonymity | `test_anonymous_bar` | libraries absent for the anonymous user (line 214 then, 237 now) |
| Activities stored without the bar's scope | `test_workflow_editor_bar_is_separate` | line 189, libraries still hidden in the analysis bar |
| Nothing synced to local storage | `test_hide_and_show_activity` | line 24, libraries hidden after the reload |
| `toggleSidebar` guard removed | `test_activity_with_panel_and_page` | line 209, panel kept open |

Not mutated: the three masthead tests, `test_logout` and the flatten test.

## Not done

- **No Selenium run.** The new test ran under Playwright only. It needs the branch's Selenium pass.
- **No second addition.** The other neighbours (drag reorder, dropping on the bar, config-dependent masthead) were already ruled out in the re-scope debrief.
- `doc/source/dev/writing_tests.md` was not re-read in full; the tests were checked against the best-practice list in the vault's E2E writing note.

## Product bugs

None new.
