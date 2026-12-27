# Implementation debrief: toolshed_install_tool_panel_26_2

**STATUS: READY.** John approved the scope expansion on 2026-12-27; it is in, re-hardened, and `test_admin_toolshed` has now passed on `release_26.2` under Playwright and Selenium. Polish is launched. No PR: it stops at John's final review.

The branch is pushed to `jmchilton` at `543629be80a`: 9 commits on `release_26.2`, 691 lines added and 112 removed in 11 files (application code +120/−52, unit tests +465/−18, browser test, helpers and selectors +106/−42).

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/toolshed_install_tool_panel_26_2/differential-review/snapshots/20261227T180308Z-hardening-543629be80ae.json
  hardening @ 543629be80ae vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261227T175920Z-hardening-dfae32bb2219:
    commits: 7 same, 1 rebased, 1 changed, 0 new, 0 dropped
    hunks:   30 carried, 1 changed, 0 new, 0 dropped
    changed cc79d6367ca7 Refresh the tool panel after Tool Shed installs (2 differing hunks)
```

The previous debrief, from when the branch was parked on the scope decision, is in [earlier_drafts/1/](earlier_drafts/1/implementation_debrief.md). Its account of what hardening changed in the first eight commits still holds.

## What reloads when

This is the behaviour the PR description should state. All of it is client-side.

- **When the install or uninstall request is answered**, the tool store forgets its cached tools, tags, searches and panel sections. This happens wherever the admin is in the app by then.
- **When the open details row sees a revision reach Installed or Uninstalled**, the same. This is the fallback for a request that fails or hangs while Galaxy works on, and it only works while the row is open.
- **An open tool panel reloads** as soon as the store forgets its tools. A closed one loads fresh when next opened.
- **The install dialog's Target Section list** is refetched while the details row is open.
- **Nothing reloads** for installs made by another admin, through the API or by ephemeris, or for a request that was cut off after the details row was closed. A page reload is still needed there.
- **Not refreshed by this branch:** an open interactive tools panel keeps its list, and the command palette lists no recent or favourite tools until the next tool search.

[implementation_rescope_debrief.md](implementation_rescope_debrief.md) has the re-scope in detail.

## Browser test

`test_admin_toolshed` installs from the main Tool Shed, which answered again from 17:04 UTC on 2026-12-27. Every run below had `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR` unset, so a failure would have been a failure. None was a skip.

| Run | Code | Backend | Result |
| --- | --- | --- | --- |
| gx_standing's | `664a104d4e6` (before the re-scope) | Playwright | passed |
| Green | `543629be80a` | Playwright | passed |
| Green | `543629be80a` | Selenium | passed |
| Red A: nothing refreshes the tool store | mutated | Playwright | failed at `tool_open`, as the recipe predicts |
| Red B: only installs refresh it | mutated | Playwright | failed in `tool_panel_assert_tool_absent`, at the "No results found" wait, as predicted |

The source was restored after the red runs and the client rebuilt from the head.

Three earlier runs were invalid through my own script errors and are not counted: a Selenium run that never started a browser (twice, for a missing display library and then a missing driver on `PATH`), a "red A" whose mutation did not apply (so it passed, as unmutated code should), and a "red B" whose mutation broke the page.

The green runs happened on `dfae32bb221` plus two uncommitted screenshot lines, which is the same tree as `543629be80a`. An earlier Playwright run on `dfae32bb221` without those lines also passed.

**Not covered in a browser:** closing the details row before the installation finishes. The test repository installs in a few seconds, so the browser test cannot get there first. That path is covered by two unit tests that hold the request, close the details, and then finish the work.

## What else was verified

- **Unit tests:** `components/Toolshed/`, `toolStore.test.ts` and `Panels/ToolPanel.test.ts` pass, 52 tests in 12 files. Five mutations of the new code each fail a test.
- **Client type check:** whole-project `vue-tsc --noEmit` passes with no errors.
- **Lint and format:** eslint (no errors) and prettier on the changed client files; ruff and black on the test file.
- **Screenshots:** nine, see [screenshot_debrief.md](screenshot_debrief.md).

## What was not verified

- **Fork CI on `543629be80a`.** The push was the last step; nobody has read the result.
- **The full client unit suite.** Only the three locations above were run.
- **mypy** was not rerun; the only Python change since the last run is three lines in the test.

## Decisions still open for John

- **The `allToolsDropped` flag in the tool store.** Unchanged and still his to decide: keep it, accept the one-tool panel case, or backport `dev`'s `allToolsLoaded`. The earlier debrief has the detail.
- **`@flakey` on `test_admin_toolshed`.** Left as is. The test has now passed on both backends, which was the condition two hardening steps set for swapping it to `skip_if_toolshed_down`.

## Steps run

| Step | Result |
| --- | --- |
| Brain research | [brain_research.md](brain_research.md) |
| Test challenge | [test_challenges_debrief.md](test_challenges_debrief.md), first eight commits |
| E2E polish | [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md); its red/green recipe was run, see above |
| Performance challenge | [performance_challenges_debrief.md](performance_challenges_debrief.md), first eight commits |
| Codex review | [codex_review.md](codex_review.md), and again on the re-scope commit |
| Quality review | [thermo_nuclear_review.md](thermo_nuclear_review.md), first eight commits |
| Baseline refactor | [baseline_refactor.md](baseline_refactor.md); commit 8 is now `cc79d6367ca` |
| Scope evaluation | [scope_evaluation.md](scope_evaluation.md): expand, modestly. Approved and done |
| Re-scope review | [subagents/rescope_review.md](subagents/rescope_review.md) |
| Branch checks | run, see above |
| Screenshots | [screenshot_debrief.md](screenshot_debrief.md) |

## Forward merge

`dev`'s store also tracks `allToolsLoaded` and missing-tool requests, which `invalidate()` must reset there. `galaxy_ui_driver` carries that version, but it predates the two guards added here. On `dev`, drop `allToolsDropped` in favour of `allToolsLoaded`, and send the all-tools request through `fetchCurrent`, clearing any in-flight `allToolsRequest`. `dev` already has `admin.toolshed.installed_only` and `upgrade_notification` selectors for its own markup; keep those and take this branch's version of the test. `dev` changed one import line in `RepositoryDetails/Index.vue`, so the re-scope commit should merge with at most a trivial conflict there.
