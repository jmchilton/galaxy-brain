---
upstream_base_branch: dev
parent_branch: selenium_standalone_package
---
# galaxy_ui_driver

- [Compare](https://github.com/galaxyproject/galaxy/compare/selenium_standalone_package...jmchilton:galaxy:galaxy_ui_driver?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver)
- [Standing record](../../../../../agents/gx_standing/standing_branches/galaxy_ui_driver/index.md) · [tracking history](tracking_history.md)

## Status

Restacked 2026-12-29 onto `selenium_standalone_package` `961cb7cc937`: 27 commits, head `1bc89beb59f`. The seven dataset test commits (#25574) and the workflow preview commit (#25551) are dropped because `dev` has them.

No PR.

Fork CI is running on `1bc89beb59f`; the last head, `ec90f2b63b3`, passed.

## Standing instructions

- Do not PR alone or polish (John, 2026-10-06). Children come out as their own PRs; the standing record tracks them.
- gxui stays the tip commit. Galaxy fixes go below it, one per commit; drop each when its PR merges.
- Restacking and force-with-lease pushes to `jmchilton` are a standing OK.
- Based on `dev` since 2026-12-26 (John). It sat on `release_26.2` from 2026-10-20 for 26.2 QA.
- Commits only gxui motivates (CDP port, saved storage state) go up with gxui.

Earlier tips on `jmchilton`: `galaxy_ui_driver_backup_20261226` (`cdbfecd0b71`), `galaxy_ui_driver_backup_20261228` (`30b94c50c6d`) and `galaxy_ui_driver_backup_20261229` (`ec90f2b63b3`).
