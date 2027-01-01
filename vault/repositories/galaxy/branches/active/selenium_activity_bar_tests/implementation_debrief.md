# Implementation debrief: selenium_activity_bar_tests

Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

**STATUS: READY**

Nineteen new browser tests of the Activity Bar, the panels around it, the masthead and Apply Rules, with the selectors and helpers they need, in 25 commits on `dev`. Head `1ba08185f4a`, base `origin/dev` `f7bed96c7b2`, 16 files, 637 added and 31 removed lines. Fork CI is green on this head on both browser backends.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_activity_bar_tests/differential-review/snapshots/20270101T112626Z-hardening-1ba08185f4a7.json
  hardening @ 1ba08185f4a7 vs origin/dev (merge-base f7bed96c7b2a)
  since 20270101T095140Z-hardening-4ea7dd7f4eff:
    commits: 0 same, 25 rebased, 0 changed, 0 new, 0 dropped
    hunks:   26 carried, 0 changed, 0 new, 0 dropped
```

The snapshot before it (`20270101T095140Z-hardening-4ea7dd7f4eff`) is the same series on the older base; its comparison with the `implementation` snapshot was 0 same, 4 rebased, 5 changed, 16 new, 10 dropped commits.

## What is on the branch

| Commits | Content |
|---|---|
| 1–2 | The two renames from `galaxy_ui_driver`: `history_panel_multi_operation_select_hid`, and `preferences.activity` to `activity_bar.more` |
| 3–4 | Selectors and helpers for the Activity Bar and its More panel; `wait_for_path` |
| 5–6 | Two existing tests use the new helpers; `test_logout` checks the masthead; three dead selectors dropped |
| 7–18 | `test_activity_bar.py`, one test per commit: hide and show, hidden by default, open from More, search, reset, per-user bar, toggle/swap/close and reload, workflow editor bar, panel-and-page activity, anonymous bar, History Graphs panel, keyboard activation |
| 19–21 | `test_panels.py`: collapse and expand the history panel, resize the side panel from the keyboard, hide panels and masthead from the URL |
| 22–24 | `test_masthead.py`: logged out and logo, logged in and user menu, Help opens About |
| 25 | `test_tool_form.py`: flatten `list:list:paired` with Apply Rules from the rule builder menus |

Product code changes are inert attributes on three Vue components (`ActivitySettings.vue`, `ActivityBar.vue`, `ActivityBarHeader.vue`): `data-activity-id` and `data-description`. No stock tour uses a selector this branch touches.

## Choices

- **Extraction.** The four `galaxy_ui_driver` commits were taken as asked, with `53757906691` split into a masthead commit and a flatten commit. Nothing only `gxui` uses came along.
- **The version on `dev` wins.** Tests were adapted to `dev`'s markup; selectors use ids, `data-activity-id` and `data-description`, not text or layout.
- **Helpers first, then one test per commit.** No "Baseline tests" commits: the whole branch is tests of current behavior, and the baseline refactor step found nothing to move ([`baseline_refactor.md`](baseline_refactor.md)).
- **`wait_for_path`** compares the parsed path and requires an empty query, so a click that navigates is waited on without a sleep.
- **Widths** in the resize test are the rendered CSS width, compared within half a pixel, because the two backends round differently.
- **Keyboard over drag.** The collapse button and the resize separator are reached with Tab and arrow keys. A single synthetic hover doesn't reveal the collapse button under Playwright, and drags are unreliable on both backends.

## Scope

The original scope was three tests and two renames. John gave room to expand (2026-12-30), and two expansions were taken without parking; each was reviewed and is described in [`implementation_rescope_debrief.md`](implementation_rescope_debrief.md).

1. [`selenium_activity_bar_tests_alt_original_scope`](alts/original_scope.md): the extraction alone, six commits.
2. [`selenium_activity_bar_tests_alt_first_expansion`](alts/first_expansion.md): 20 commits, the Activity Bar and masthead tests.
3. The working branch: five more tests (History Graphs panel, keyboard activation, and the three panel tests) and a reload check.

The third [scope evaluation](scope_evaluation.md) recommends keeping the branch as it is: what remains untested nearby is thin, a repeat, or needs a drag or server configuration.

## Checks

- **Fork CI on `1ba08185f4a`**: every workflow that ran is green, including [Selenium tests](https://github.com/jmchilton/galaxy/actions/runs/53131774023) (319 and 286 passed in its two jobs, none failed) and Playwright tests (321 and 289 passed). The branch's new and changed tests are among the passes on both. macOS startup got no runner, as expected; Build docs was still running when this was written.
- **Fork CI on the earlier base** (`4ea7dd7f4ef`, base `83f14d24a3d`): the [Selenium run](https://github.com/jmchilton/galaxy/actions/runs/53121760475) had one failure, `test_build_paired_list_swapped`. That base lacked #25634; `dev` got it by forward merge, I rebased onto it, and the test passes on the new head.
- **Local**, before the rebase: all 22 new or changed tests passed under Selenium in one pass with no reruns, and under Playwright ([`polish_e2e_tests_debrief.md`](polish_e2e_tests_debrief.md)). After the rebase only ruff, black, isort and `test_navigation_components.py` were rerun locally; CI covers the rest.
- **Each test fails without what it covers**: shown by client mutations for 18 of the 19 new tests ([`test_challenges_debrief.md`](test_challenges_debrief.md)). The flatten test and the `test_logout` change are covered by reasoning only.
- **Static**: ruff, black, isort and prettier clean; mypy on the changed files adds only untyped-def notes on new test functions; eslint shows one warning that is already on `dev`.
- **Merges**: `git merge-tree` reports no conflict with `selenium_tool_form_tests` (`0fca66147da`), `selenium_interactive_tool_tests` (`1f665297e92`) or `origin/dev`. The branch doesn't depend on either sibling.
- **Reviews**: two rounds each of Codex review and maintainability review, and a subagent review after each expansion. Their debriefs list what was declined; the main ones are a DOM readiness marker (a product change), non-default `logo_url` and registration-disabled servers.
- **Screenshots**: 23, viewed, none wrong ([`screenshot_debrief.md`](screenshot_debrief.md)).

## Product bugs found, not fixed here

Recorded as incubating issues:

- `activity_bar_drop_creates_no_activity`: dropping a dataset on the Activity Bar creates no activity. A test of it was written and removed.
- `workflow_editor_options_panel_closes_on_change`: the editor's Options panel closes when an activity is hidden or shown.
- `activity_bar_second_reset_no_effect`: a second reset of the Activity Bar has no effect.

Seen and not filed:

- `HistoryGraphPanel.vue` marks a card as current on any route with a `historyId` parameter.
- `workflow_editor_click_option` and `workflow_editor_click_options` have no callers; `_.left_panel_collapse` still has none.

## Not covered

- Dragging: reordering activities, dropping onto the bar, resizing with the mouse.
- Activities that need server configuration (interactive tools, a non-default `logo_url`, registration disabled).
- The tests in other files that could use the new helpers were left alone, apart from the two converted in commit 5.

## Process deviations

- The first scope evaluation ran before a first hardening pass, and in round 2 the reviews ran before the test challenge.
- Some hardening steps were combined in one subagent, and the third scope evaluation and baseline refactor ran read-only beside the polish step.
- Memory pressure on the host caused page-load timeouts in some local Selenium runs; those tests were rerun and passed before anything was diagnosed.
