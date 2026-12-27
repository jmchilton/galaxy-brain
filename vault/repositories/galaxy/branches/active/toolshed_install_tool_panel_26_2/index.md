---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/tool_panel_stale_after_toolshed_install
---
# Refresh the tool panel after Tool Shed installs

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:toolshed_install_tool_panel_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/toolshed_install_tool_panel_26_2)

## Status

Extracted from `galaxy_ui_driver` onto `release_26.2` 2026-12-26: 1 commit, head `002fe1bf1fb`; not yet hardened or polished.

No PR.

Fork CI has two unrelated reds: packages (3.15) lost its connection to an RO-Crate context server, and macOS startup never got a runner.

## Scope

The client caches tools, panel sections and searches for the page session, so a tool installed or uninstalled from Admin > Install and Uninstall stays wrong in the panel until a reload. `toolStore.invalidate()` clears those caches when a watched revision reaches Installed or Uninstalled.

- `toolStore.test.ts` covers it, and fails if the tool cache isn't cleared.
- `test_admin_toolshed` installs through a new `admin_toolshed_install` helper, then opens the tool without a reload. It passed on `galaxy_ui_driver`'s old 26.2 base; a rerun on this branch 2026-12-26 stopped at the repository search because the main Tool Shed wasn't responding, so it is still unverified here. CI doesn't vouch for it: `@flakey` turns any failure into a skip, and the test is skipped on every recent upstream run on `dev` and `release_26.2` (checked 2026-12-26).

`dev`'s store also tracks `allToolsLoaded` and missing-tool requests, which `invalidate()` must reset there. `galaxy_ui_driver` carries that version; use it for the forward merge.
