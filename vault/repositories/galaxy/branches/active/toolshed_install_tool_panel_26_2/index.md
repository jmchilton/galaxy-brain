---
upstream_base_branch: release_26.2
pr: 25550
related_records: galaxy/issues_incubator/tool_panel_stale_after_toolshed_install
pr_title: "[26.2] Fix tool panel staying stale after a Tool Shed install or uninstall"
---
# Refresh the tool panel after Tool Shed installs

- [PR #25550](https://github.com/galaxyproject/galaxy/pull/25550)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/toolshed_install_tool_panel_26_2)

## Status

Head `765a222f9df`, approved by John, who had reviewed all diffs at that SHA ([human_review.md](human_review.md)).

Draft [#25550](https://github.com/galaxyproject/galaxy/pull/25550) opened 2026-12-27 against `release_26.2`; undraft once CI is green.

Fork CI on `765a222f9df` was still running when the PR opened; nothing had failed.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md)

## Decisions for John

- **Before screenshot:** open. The description has no picture of the stale panel on `release_26.2`; getting one takes a client build and browser run of the base. See [polish_debrief.md](polish_debrief.md).
- **No upstream issue:** the opener names no issue number, because [the incubator record](../../../issues_incubator/incubating/tool_panel_stale_after_toolshed_install/index.md) has not been filed.

- **Scope: decided.** John approved the expansion on 2026-12-27 (by voice, relayed by gx_standing): also refresh when the install or uninstall request is answered, kept small and client-side. Done in `543629be80a`; see [implementation_rescope_debrief.md](implementation_rescope_debrief.md). The branch before it is `toolshed_install_tool_panel_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- **`allToolsDropped`:** still open. A three-line store flag that borrows the idea of `dev`'s `allToolsLoaded`; keep it, accept the one-tool panel case, or backport `dev`'s flag. See [earlier_drafts/1/implementation_debrief.md](earlier_drafts/1/implementation_debrief.md).
- **`@flakey`:** still open, left as is. The test has now passed on both backends; swap for `skip_if_toolshed_down`?

## Scope

The client caches tools, panel sections and searches for the page session, so a tool installed or uninstalled from Admin > Install and Uninstall stays wrong in the panel until a reload. `toolStore.invalidate()` clears those caches, an open tool panel reloads, the install dialog's section list follows, and the command palette loads its tools again when next opened.

Two things trigger it, both client-side:

- The install or uninstall request being answered, wherever the admin is by then.
- The open details row seeing a revision reach Installed or Uninstalled, for a request that fails or hangs while Galaxy works on.

The PR description should state this client-side-only scope and what reloads when; the list is in [implementation_debrief.md](implementation_debrief.md). Installs by another admin, the API or ephemeris still need a page reload.

It also stops a closed repository details row from polling again after a tab switch, which predates the branch.

## Browser test

`test_admin_toolshed` passed on `release_26.2` at `543629be80a` (the commit before polish's command palette fix) under Playwright and Selenium on 2026-12-27, with `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR` unset. Both red runs from [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md) failed where predicted. The table of runs is in [implementation_debrief.md](implementation_debrief.md); screenshots are indexed in [screenshot_debrief.md](screenshot_debrief.md).

- CI still doesn't vouch for it: `@flakey` turns any failure into a skip there. A skip is not a pass.
- Closing the details row before the installation finishes is covered by unit tests only; the test repository installs too fast for the browser test to get there first.

## Forward merge

`dev`'s store also tracks `allToolsLoaded` and missing-tool requests, which `invalidate()` must reset there. `galaxy_ui_driver` carries that version; use it, then add this branch's two guards: drop `allToolsDropped` in favour of `allToolsLoaded`, and send the all-tools request through `fetchCurrent`. Keep `dev`'s `installed_only` and `upgrade_notification` selectors, and take this branch's version of the test.
