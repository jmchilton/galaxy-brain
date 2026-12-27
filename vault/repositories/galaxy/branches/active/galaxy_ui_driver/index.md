---
upstream_base_branch: dev
parent_branch: selenium_standalone_package
---
# galaxy_ui_driver

- [Compare](https://github.com/galaxyproject/galaxy/compare/selenium_standalone_package...jmchilton:galaxy:galaxy_ui_driver?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver)
- [Standing record](../../../../../agents/gx_standing/standing_branches/galaxy_ui_driver/index.md) · [tracking history](tracking_history.md)

## Status

Restacked onto `dev` `7a37cb6d63d` 2026-12-26: 36 commits on `selenium_standalone_package`, head `5932b0a3a5b`.

No PR.

Fork CI on `5932b0a3a5b` fails three of this branch's own Playwright tests on the `dev` client: `test_run_from_preview_and_import` and `test_paste_content_spaces_to_tabs` are fixed locally but not yet run or pushed, and `test_tool_form_fill_multiple_datasets_runs_one_job_each` loses its first pick, cause unknown.

## Standing instructions

- Do not PR alone or polish (John, 2026-10-06). Children come out as their own PRs; the standing record tracks them.
- gxui stays the tip commit. Galaxy fixes go below it, one per commit; drop each when its PR merges.
- Restacking and force-with-lease pushes to `jmchilton` are a standing OK.
- Based on `dev` since 2026-12-26 (John). It sat on `release_26.2` from 2026-10-20 for 26.2 QA.
- Commits only gxui motivates (CDP port, saved storage state) go up with gxui.

The pre-restack tip is `jmchilton/galaxy_ui_driver_backup_20261226` (`cdbfecd0b71`).
