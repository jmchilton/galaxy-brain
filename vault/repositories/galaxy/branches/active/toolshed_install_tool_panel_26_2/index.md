---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/tool_panel_stale_after_toolshed_install
---
# Refresh the tool panel after Tool Shed installs

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:toolshed_install_tool_panel_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/toolshed_install_tool_panel_26_2)

## Status

Re-scoped and re-hardened 2026-12-27 (9 commits, head `543629be80a`); polish is launched. See [implementation_debrief.md](implementation_debrief.md).

No PR: it stops at John's final review.

Fork CI on `543629be80a` has not been read.

## Decisions for John

- **Scope: decided.** John approved the expansion on 2026-12-27 (by voice, relayed by gx_standing): also refresh when the install or uninstall request is answered, kept small and client-side. Done in `543629be80a`; see [implementation_rescope_debrief.md](implementation_rescope_debrief.md). The branch before it is `toolshed_install_tool_panel_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- **`allToolsDropped`:** still open. A three-line store flag that borrows the idea of `dev`'s `allToolsLoaded`; keep it, accept the one-tool panel case, or backport `dev`'s flag. See [earlier_drafts/1/implementation_debrief.md](earlier_drafts/1/implementation_debrief.md).
- **`@flakey`:** still open, left as is. The test has now passed on both backends; swap for `skip_if_toolshed_down`?

## Scope

The client caches tools, panel sections and searches for the page session, so a tool installed or uninstalled from Admin > Install and Uninstall stays wrong in the panel until a reload. `toolStore.invalidate()` clears those caches, an open tool panel reloads, and the install dialog's section list follows.

Two things trigger it, both client-side:

- The install or uninstall request being answered, wherever the admin is by then.
- The open details row seeing a revision reach Installed or Uninstalled, for a request that fails or hangs while Galaxy works on.

The PR description should state this client-side-only scope and what reloads when; the list is in [implementation_debrief.md](implementation_debrief.md). Installs by another admin, the API or ephemeris still need a page reload.

It also stops a closed repository details row from polling again after a tab switch, which predates the branch.

## Browser test

`test_admin_toolshed` passed on `release_26.2` at `543629be80a` under Playwright and Selenium on 2026-12-27, with `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR` unset. Both red runs from [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md) failed where predicted. The table of runs is in [implementation_debrief.md](implementation_debrief.md); screenshots are indexed in [screenshot_debrief.md](screenshot_debrief.md).

- CI still doesn't vouch for it: `@flakey` turns any failure into a skip there. A skip is not a pass.
- Closing the details row before the installation finishes is covered by unit tests only; the test repository installs too fast for the browser test to get there first.

## Forward merge

`dev`'s store also tracks `allToolsLoaded` and missing-tool requests, which `invalidate()` must reset there. `galaxy_ui_driver` carries that version; use it, then add this branch's two guards: drop `allToolsDropped` in favour of `allToolsLoaded`, and send the all-tools request through `fetchCurrent`. Keep `dev`'s `installed_only` and `upgrade_notification` selectors, and take this branch's version of the test.
