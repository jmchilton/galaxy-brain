# Initial implementation debrief

The pure extraction is on the `jmchilton` remote at `06cbd3a5c4b`: six commits on upstream `dev` at `83f14d24a3d`.

1. **Rename `history_panel_muli_operation_select_hid`** to `..._multi_...`.
2. **Rename `preferences.activity` to `activity_bar.more`.**
3. **Selectors for the More panel's stars.** `activity_bar.settings.hide` and `.show`, with three inert attributes on `ActivitySettings.vue`.
4. **`test_hide_and_show_activity`**, in a new `test_activity_bar.py`.
5. **`test_masthead_logged_out_and_home_logo`**, in `test_login.py`.
6. **`test_run_apply_rules_flatten_list_list_paired_from_menus`**, in `test_tool_form.py`.

## Differences from the source commits

- **Selectors.** The source matched More panel rows on title text and `data-title`. This branch adds `data-activity-id` on each row and `data-description` on its star, and selects on those.
- **Activity button.** The source added `activity_bar.item(id=...)`. `dev` names activity buttons per group, so the test uses `libraries.activity`.
- **Waits.** The hide and show test waits for the logged-in masthead before touching the bar, because the bar shows its defaults until the user's own bar loads. The masthead test polls the URL after the logo click.
- **Docstrings** naming GTN FAQs were dropped.

## Checks

| Check | Result |
|---|---|
| Three new tests, Playwright | pass |
| Three new tests and four tests that use the renamed helpers, Selenium (Chrome for Testing 159) | 7 passed |
| `ActivityBar` vitest files, `test_navigation_components.py` | pass |
| ruff, black, isort, prettier | clean |
| Stock tours | none uses a touched selector |
| `git merge-tree` with `selenium_interactive_tool_tests` | clean |
| `git merge-tree` with `selenium_tool_form_tests` (`b537b47fa37`, not yet rebased) | one conflict, which that branch has with `dev` itself |

## Review

[`subagents/implementation_review.md`](subagents/implementation_review.md): nothing serious; four points applied.

## Scope

[`scope_evaluation.md`](scope_evaluation.md) was run early, because the request asked for an expansion. It recommends seven more Activity Bar tests and logged-in masthead tests now, and the workflow editor's bar and drag and drop as a second expansion.

## Snapshot

```
created .../differential-review/snapshots/20261231T232910Z-implementation-06cbd3a5c4b5.json
  implementation @ 06cbd3a5c4b5 vs origin/dev (merge-base 83f14d24a3de)
  first snapshot: 6 commits, 11 files, 14 hunks
```
