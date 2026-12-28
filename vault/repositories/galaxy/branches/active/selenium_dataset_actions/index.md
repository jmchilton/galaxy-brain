---
upstream_base_branch: dev
---
# Dataset UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_dataset_actions?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_dataset_actions)

## Status

Hardened 2026-12-28 and ready for review: 11 commits on `dev` `395f2e4ecab`, head `7ee9099e5df`; see the [implementation debrief](implementation_debrief.md).

No PR.

Fork CI is running on `7ee9099e5df`; all the branch's tests pass locally under Playwright.

## Scope

The dataset tests from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md), one per commit: reporting an error from the bug icon, changing and converting a datatype, Copy Link, the Datasets list, Show Related Items toggling off, and tool stdout/stderr on Dataset Details.

Changed from the standing branch:
- Save and Create Dataset on the Datatypes tab get ids (`dataset-attributes-datatype-save`, `dataset-attributes-convert`), like their neighbors, instead of layout-based selectors.
- `edit_dataset_auto_detect_datatype` is left out. Only gxui uses it, and it would undo the merged `_click_and_assert_success_alert` helper.

Added while hardening:
- Three Datasets list tests: Delete Selected, Copy Selected and the row's history link. The seven-commit original is the alt [`original_scope`](alts/original_scope.md).
- `history_selector_modal_select`, in its own commit, used by `history_panel_switch_to` and the upload helper.
- Classes `error-btn`, `copy-link-btn` and `dataset-error-tab`, and a `history-link-name` span in `SwitchToHistoryLink.vue`.

When this merges, drop the seven matching commits from `galaxy_ui_driver` and take this branch's helpers and selectors; hardening changed them.

## Decisions

- 2026-12-28, John: start the dataset tests. They target `dev`.
