---
upstream_base_branch: dev
---
# Dataset UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_dataset_actions?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_dataset_actions)

## Status

Extracted 2026-12-28, not hardened yet: 7 commits on `dev` `0fb751abbfb`, head `1eaf32984e4`.

No PR.

Fork CI is running on `1eaf32984e4`; the tests haven't been run locally on this base.

## Scope

The dataset tests from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md), one per commit: reporting an error from the bug icon, changing and converting a datatype, Copy Link, the Datasets list, Show Related Items toggling off, and tool stdout/stderr on Dataset Details.

Changed from the standing branch:
- Save and Create Dataset on the Datatypes tab get ids (`dataset-attributes-datatype-save`, `dataset-attributes-convert`), like their neighbors, instead of layout-based selectors.
- `edit_dataset_auto_detect_datatype` is left out. Only gxui uses it, and it would undo the merged `_click_and_assert_success_alert` helper.

When this merges, drop the seven matching commits from `galaxy_ui_driver` and take the new selectors.

## Decisions

- 2026-12-28, John: start the dataset tests. They target `dev`.
