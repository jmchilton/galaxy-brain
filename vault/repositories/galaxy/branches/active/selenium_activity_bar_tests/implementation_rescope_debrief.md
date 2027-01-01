# Re-scope debrief

The extraction was three tests and two renames. The request asked for an expansion, so the scope evaluation ran right after the extraction's review instead of after a hardening pass; [its first round](earlier_drafts/1/scope_evaluation.md) recommended its scopes B, C and D1. The original scope is kept as [`selenium_activity_bar_tests_alt_original_scope`](alts/original_scope.md).

## What the expansion added

- **Eight Activity Bar tests** in `test_activity_bar.py`: showing an activity hidden by default, opening activities from the More panel, searching it, Reset, a bar per user, toggling and closing the side panel, the workflow editor's separate bar, and the anonymous bar.
- **Two masthead tests** in `test_login.py`: the logged-in user menu, and Help opening About.
- **Helpers.** `activity_bar_open_more`, `activity_bar_more_listed_ids` and `wait_for_path` in `navigates_galaxy.py`; two existing tests now use them.
- **Selectors.** An `activity_bar` group with generic `item`, `active_item`, `close_panel` and `panel`, and a `settings` group for the More panel. Inert additions only: one class on `SettingsPanel.vue`, one more `data-description` on `ActivitySettings.vue`.
- **Cleanup.** `test_logout` asserted a selector nothing renders, so it always passed; it now checks the masthead. Three dead selectors are gone.

## Left out

- **Dropping a dataset or workflow on the bar** (scope D2, D4). The product's drop handling is broken; the test was written, failed, and was removed.
- **Drag reorder** (D3): needs real pointer moves and is the most exposed to the open phone-layout PR #25498.
- **Config-dependent masthead** (C3, C4: no Register without local accounts, brand and logo). These need integration tests with their own Galaxy.
- **Rule builder** beyond the flatten test.

## Product bugs found, recorded, not fixed

- [Dropping on the Activity Bar creates no activity](../../../issues_incubator/incubating/activity_bar_drop_creates_no_activity/index.md), since 25.1 by reading.
- [The editor's Options panel closes whenever the workflow changes](../../../issues_incubator/incubating/workflow_editor_options_panel_closes_on_change/index.md). The editor bar test re-opens the panel before its second click because of it.
- [A second Reset restores nothing](../../../issues_incubator/incubating/activity_bar_second_reset_no_effect/index.md).

## Review

[`subagents/expansion_review.md`](subagents/expansion_review.md): nothing blocking; nearly all points applied.
