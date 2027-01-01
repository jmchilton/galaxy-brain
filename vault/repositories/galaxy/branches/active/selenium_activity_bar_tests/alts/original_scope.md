# `selenium_activity_bar_tests_alt_original_scope`

The pure extraction from `galaxy_ui_driver`, at `06cbd3a5c4b` on the `jmchilton` remote: six commits on `dev`.

- Two renames: `history_panel_multi_operation_select_hid` and `activity_bar.more`.
- `activity_bar.settings.hide` and `.show`, with three inert attributes on `ActivitySettings.vue`.
- Three tests: hide and show an activity, the logged-out masthead, flattening `list:list:paired`.

The parent branch adds ten tests of the Activity Bar and masthead, more selectors, two helpers and a cleanup of dead selectors. The hide and show test here uses `libraries.activity`; the parent uses `activity_bar.item`.
