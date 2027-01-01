Run via claude-fable-5-2 at unspecified effort.

Screenshots successfully obtained.

# Screenshots: selenium_activity_bar_tests

23 screenshots, recorded under Playwright with `GALAXY_TEST_SCREENSHOTS_DIRECTORY` set, are in `screenshots/` (gitignored). Each was opened and checked against the state its name claims.

The branch changes no UI beyond inert attributes, so no existing test needed a new screenshot.

## Index

| File | Test | Shows |
|---|---|---|
| `activity_bar_libraries_hidden.png` | `test_hide_and_show_activity` | More panel open; Libraries row unstarred and gone from the bar |
| `activity_bar_rules_shown_and_active.png` | `test_show_activity_hidden_by_default` | Rule-based Data Import on the bar, highlighted, its page in the center |
| `activity_bar_more_panel.png` | `test_open_activity_from_more_panel` | More panel listing every activity |
| `activity_bar_visualizations_panel.png` | `test_open_activity_from_more_panel` | Visualizations side panel open over the Rules page, Visualization highlighted |
| `activity_bar_more_search_match.png` | `test_search_more_panel` | search "Librar" lists only Libraries |
| `activity_bar_more_no_matches.png` | `test_search_more_panel` | "No matching activities found." |
| `activity_bar_reset_confirm.png` | `test_reset_restores_default_activities` | "Restore Activity Bar Defaults" dialog over a changed bar |
| `activity_bar_side_panel_closed.png` | `test_toggle_and_close_side_panel` | bar with no side panel and no highlighted activity |
| `activity_bar_workflow_editor_options.png` | `test_workflow_editor_bar_is_separate` | workflow editor with its own bar and the Workflow Options panel |
| `activity_bar_multiview_panel_and_page.png` | `test_activity_with_panel_and_page` | Select Histories side panel beside the History Multiview page |
| `activity_bar_history_graphs_panel.png` | `test_history_graphs_panel` | History Graphs panel with three history cards, none marked |
| `activity_bar_history_graph_chosen.png` | `test_history_graphs_panel` | chosen history's card outlined; the center reports the history is empty |
| `activity_bar_libraries_opened_with_keyboard.png` | `test_keyboard_activation` | Libraries page open, Libraries focused and highlighted on the bar |
| `activity_bar_anonymous.png` | `test_anonymous_bar` | the six activities an anonymous user gets, no More button, Login and Register in the masthead |
| `history_panel_collapsed.png` | `test_collapse_and_expand_history_panel` | history panel gone, expand button at the top right |
| `left_panel_widened_with_keyboard.png` | `test_resize_left_panel_with_keyboard` | tool panel two steps wider, drag handle focused |
| `about_without_panels_and_masthead.png` | `test_hide_panels_and_masthead` | About page alone |
| `about_without_panels.png` | `test_hide_panels_and_masthead` | About page under the masthead, no bar or history panel |
| `about_without_masthead.png` | `test_hide_panels_and_masthead` | About page between the bar and the history panel, no masthead |
| `masthead_logged_out.png` | `test_logged_out_and_home_logo` | masthead with Login and Register on the About page |
| `masthead_user_menu.png` | `test_logged_in` | user menu open with Preferences and Sign Out |
| `about_page.png` | `test_help_opens_about` | About page after clicking Help |
| `tool_apply_rules_flatten_list_list_paired_from_menus.png` | `test_run_apply_rules_flatten_list_list_paired_from_menus` | rule builder with the six rules and the flattened two-row table |

## Problems and fixes

- **Loading spinners.** In the first recording ten images showed their state with a "Loading ..." message still on the page: Loading Toolbox (`masthead_logged_out`, `masthead_user_menu`, `about_page`, `history_panel_collapsed`, `about_without_masthead`), Loading visualizations (`activity_bar_visualizations_panel`), Loading History (`activity_bar_multiview_panel_and_page`), Loading history graph (`activity_bar_history_graph_chosen`) and Loading license information (`about_without_panels_and_masthead`). A new helper, `wait_for_loading_messages_to_clear()`, now runs before those screenshots. All were recorded again and are settled.
- **One tooltip.** `about_page.png` shows the Help button's tooltip, because the pointer is still on the button the test clicked. `activity_bar_multiview_panel_and_page.png` shows the History Multiview tooltip for the same reason. Both are what a user would see.
- **Not viewed after the second recording:** the 13 images whose tests did not change between recordings were checked in the first recording only; the files kept are from the second, apart from the tool form image, which was recorded once.
- One Playwright run was stopped by the host for low memory before pytest started; it was started again and ran to the end.
