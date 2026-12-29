---
upstream_base_branch: dev
---
# galaxy_ui_driver

- [Compare](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:galaxy_ui_driver?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver)
- [Standing record](../../../../../agents/gx_standing/standing_branches/galaxy_ui_driver/index.md) · [tracking history](tracking_history.md)

## Status

Rebased 2026-12-29 onto `dev` `bdcf3575aba`: 27 commits, head `63d098f39bd`. Commits that landed through #25559, #25574 and #25551 are dropped.

No PR.

Fork CI is running on `63d098f39bd`; on `1bc89beb59f` the one red from this branch was `test_hide_and_show_activity`, whose selectors needed #25414's new Activity Bar markup and are fixed.

## Standing instructions

- Do not PR alone or polish (John, 2026-10-06). Children come out as their own PRs; the standing record tracks them.
- gxui stays the tip commit. Galaxy fixes go below it, one per commit; drop each when its PR merges.
- Restacking and force-with-lease pushes to `jmchilton` are a standing OK.
- Based on `dev` since 2026-12-26 (John). It sat on `release_26.2` from 2026-10-20 for 26.2 QA.
- Commits only gxui motivates (CDP port, saved storage state) go up with gxui.

Earlier tips on `jmchilton`: `galaxy_ui_driver_backup_20261226` (`cdbfecd0b71`), `galaxy_ui_driver_backup_20261228` (`30b94c50c6d`) and `galaxy_ui_driver_backup_20261229` (`ec90f2b63b3`).
