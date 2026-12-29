---
upstream_base_branch: dev
pr_title: "Add E2E tests for the Datasets list, dataset error reports and datatype changes"
pr: 25574
---
# Dataset UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/pull/25574)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_dataset_actions)

## Status

[#25574](https://github.com/galaxyproject/galaxy/pull/25574) merged into `dev` 2026-12-29 as `1e9006b8654`; the rest of this section predates the merge.

John reviewed `2ac490f9801` and approved opening the PR on 2026-12-28; see the [human review](human_review.md).

[#25574](https://github.com/galaxyproject/galaxy/pull/25574) is open, not draft, against `dev`.

Fork CI on `2ac490f9801` passed, Playwright and Integration Selenium included, except three unrelated reds: two tool framework tests and one mulled test got 503s from raw.githubusercontent.com, and one macOS startup job never got a runner.

## Scope

The dataset tests from [`galaxy_ui_driver`](../../active/galaxy_ui_driver/index.md), one per commit: reporting an error from the bug icon, changing and converting a datatype, Copy Link, the Datasets list, Show Related Items toggling off, and tool stdout/stderr on Dataset Details.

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
