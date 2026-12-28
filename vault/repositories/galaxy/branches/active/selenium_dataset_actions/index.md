---
upstream_base_branch: dev
pr_title: "Add E2E tests for the Datasets list, dataset error reports and datatype changes"
---
# Dataset UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_dataset_actions?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_dataset_actions)

## Status

Polished 2026-12-28 and waiting for John's final review: 11 commits on `dev` `395f2e4ecab`, head `2ac490f9801`; see the [polish debrief](polish_debrief.md).

No PR. The [description](pr_description.md), [titles](pr_titles.md) and [tags](pr_tags.md) are ready.

Fork CI on `2ac490f9801` passed, Playwright and Integration Selenium included, except three unrelated reds: two tool framework tests and one mulled test got 503s from raw.githubusercontent.com, and one macOS startup job never got a runner.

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
