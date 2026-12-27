---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/tool_panel_stale_after_toolshed_install
---
# Refresh the tool panel after Tool Shed installs

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:toolshed_install_tool_panel_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/toolshed_install_tool_panel_26_2)

## Status

Hardened 2026-12-27 (8 commits, head `664a104d4e6`) and parked on a scope decision; polish has not started.

No PR; it is held until `test_admin_toolshed` has passed on `release_26.2`.

Fork CI on `664a104d4e6` has not been read.

## Decisions for John

- **Scope:** [scope_evaluation.md](scope_evaluation.md) recommends also invalidating when the install or uninstall request finishes, so the refresh survives the admin closing the details row or leaving the page. About ten lines and two or three unit tests. Declining leaves that gap, to be stated in the PR description.
- **`allToolsDropped`:** a three-line store flag that borrows the idea of `dev`'s `allToolsLoaded`; keep it, accept the one-tool panel case, or backport `dev`'s flag. See [implementation_debrief.md](implementation_debrief.md).
- **`@flakey`:** swap for `skip_if_toolshed_down` once the test has passed?

## Scope

The client caches tools, panel sections and searches for the page session, so a tool installed or uninstalled from Admin > Install and Uninstall stays wrong in the panel until a reload. `toolStore.invalidate()` clears those caches when a watched revision reaches Installed or Uninstalled, an open tool panel reloads, and the install dialog's section list follows.

It also stops a closed repository details row from polling again after a tab switch, which predates the branch.

## Browser test

`test_admin_toolshed` is unverified on `release_26.2`, on Selenium and Playwright. The main Tool Shed has not answered this host since 2026-12-26, and the test installs from it. The test was largely rewritten during hardening and has never run in its current form.

- Say so plainly in the PR description until it has passed.
- CI doesn't vouch for it: `@flakey` turns any failure into a skip, and the test is skipped on every recent upstream run on `dev` and `release_26.2` (checked 2026-12-26). A skip is not a pass.
- [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md) lists what to check on the first run, with a red/green recipe. Screenshots wait on the same run.

## Forward merge

`dev`'s store also tracks `allToolsLoaded` and missing-tool requests, which `invalidate()` must reset there. `galaxy_ui_driver` carries that version; use it, then add this branch's two guards: drop `allToolsDropped` in favour of `allToolsLoaded`, and send the all-tools request through `fetchCurrent`. Keep `dev`'s `installed_only` and `upgrade_notification` selectors, and take this branch's version of the test.
