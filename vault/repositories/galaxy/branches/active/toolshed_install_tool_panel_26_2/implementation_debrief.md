# Implementation debrief: toolshed_install_tool_panel_26_2

**STATUS: BLOCKED on a scope decision.** Hardening ran to the scope evaluation, which recommends a modest expansion, so polish has not started. The browser test `test_admin_toolshed` is unverified on `release_26.2`: the main Tool Shed has not answered this host since 2026-12-26 (checked once on 2026-12-27, 15 s timeout), and the test installs from it.

The branch is pushed to `jmchilton` at `664a104d4e6`: 8 commits on `release_26.2`, 527 lines added and 73 removed in 11 files (application code +75/−13, unit tests +349/−18, browser test, helpers and selectors +103/−42).

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/toolshed_install_tool_panel_26_2/differential-review/snapshots/20261227T072758Z-hardening-664a104d4e63.json
  hardening @ 664a104d4e63 vs origin/release_26.2 (merge-base 6724495c3252)
  first snapshot: 8 commits, 11 files, 28 hunks
```

## The decision

The scope evaluation ([scope_evaluation.md](scope_evaluation.md)) recommends also calling `invalidate()` when the install or uninstall request itself finishes.

- **The gap:** the trigger only fires while the repository's details row is mounted and polling. If the admin collapses the row, runs another search, switches to Installed Only or leaves the page before the install finishes, the tool panel stays stale until a reload. The test challenge, the performance challenge, Codex (as a P1) and the quality review each raised this.
- **The proposed change:** Galaxy installs inside the request, so `POST /api/tool_shed_repositories` answers only after the repository and its dependencies are installed, and `DELETE` only after the uninstall. Calling `invalidate()` when that request returns is about ten lines and two or three unit tests. The status trigger stays as the fallback for a request a proxy cuts off.
- **What it rests on:** that the request stays open for the whole install. That is from reading the server code, not from a run.
- **If declined:** the branch can ship as it is, with the gap stated in the PR description.

Either way, these still apply: every debrief below, the unit tests, and the branch checks. An expansion needs a normal review, a rerun of the three unit test files, the client type check, and a fresh scope look. It adds nothing to the browser test.

Two smaller decisions came out of the reviews:

- **The `allToolsDropped` flag in the tool store.** On `release_26.2` the store treats "has any tool" as "has all tools". After `invalidate()`, a component that fetches one tool (job information, workflow step titles, tool links) would leave the panel listing just that tool. The quality review added a three-line private flag, with a test, to prevent that. It borrows the idea of `dev`'s `allToolsLoaded` without porting it. The alternatives are to accept the case or to backport `dev`'s flag.
- **`@flakey` on `test_admin_toolshed`.** Two steps recommend swapping it for `skip_if_toolshed_down` once the test has passed, so a real regression fails CI. The cost is a red job when the Tool Shed is slow but up. Left as is.

## What hardening changed

The branch came in as one commit (`002fe1bf1fb`, 64 lines). Hardening found five defects in or next to it and fixed them:

- **The install dialog's Target Section list stayed stale** after an install, because the component held the store's old sections object. It now follows the store. The dialog also threw on a null panel, which it can now be handed during the reload.
- **An open tool panel stuck on "Loading Toolbox"** when an install finished beside it. The panel now reloads when the store drops its tools. This was a regression from the original commit.
- **A request sent before `invalidate()` cached its stale answer.** The store now asks again.
- **The one-tool panel case** above.
- **A polling leak that predates the branch** (also on `dev`): a closed details row resumed polling every 2 s after a tab switch. It is its own commit.

The browser test was finished: no raw selectors or sleeps remain, Install and Uninstall buttons are found by revision row, three dropped screenshots are back, and after the uninstall it now asserts the tool leaves the panel without a reload.

The history was then rebuilt as 8 commits: baseline tests, the polling fix, the dialog guard, two browser-test refactors, then the fix in three commits. [baseline_refactor.md](baseline_refactor.md) has the list. A later three-line type fix was folded into commit 6, so its hashes for commits 6 to 8 are now `aaca70ff9aa`, `1a52e7975ac` and `664a104d4e6`. Hashes in the earlier debriefs name the pre-rebuild commits, which are kept on the local branch `toolshed_install_tool_panel_26_2_pre_baseline_refactor`.

## What was verified

- **Unit tests:** `toolStore.test.ts`, `components/Toolshed/` and `Panels/ToolPanel.test.ts` pass, 46 tests in 12 files. Each new test was seen to fail without its fix.
- **Client type check:** whole-project `vue-tsc --noEmit` passes. It caught two type errors that vitest had let through; both are fixed.
- **Lint and format:** `make format`, ruff, isort, eslint and prettier are clean on the changed files.
- **mypy:** the two changed Python files give the same 828 errors as on the base.
- **Selectors:** every `admin.toolshed` selector matches exactly the intended element at each step, in DOM dumped from a vitest mount of the real components. That says nothing about visibility, clicks or timing in a browser.

## What was not verified

- **`test_admin_toolshed` on `release_26.2`, on either backend.** It last passed on `galaxy_ui_driver`'s older 26.2 base, before most of the current test existed. CI does not vouch for it: `@flakey` turns a failure into a skip, and a skip is not a pass. [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md) lists what to check when the Tool Shed is back, with a red/green recipe.
- **Anything in a browser.** The dialog, tool panel and store fixes are covered by unit tests only.
- **Screenshots.** That step was not run; it needs the same browser test.
- **Fork CI on `664a104d4e6`.** The push was the last step; nobody has read the result.
- **The full client unit suite.** Only the three test locations above were run.

## Steps run

| Step | Result |
| --- | --- |
| Brain research | [brain_research.md](brain_research.md): 7 documents, no research requests |
| Test challenge | [test_challenges_debrief.md](test_challenges_debrief.md) |
| E2E polish | [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md) |
| Performance challenge | [performance_challenges_debrief.md](performance_challenges_debrief.md) |
| Codex review | [codex_review.md](codex_review.md): 3 of 5 findings fixed, 1 refuted, 1 became the scope question |
| Quality review | [thermo_nuclear_review.md](thermo_nuclear_review.md) |
| Baseline refactor | [baseline_refactor.md](baseline_refactor.md) |
| Scope evaluation | [scope_evaluation.md](scope_evaluation.md): expand, modestly |
| Branch checks | run, see above |
| Screenshots | not run |

Two corrections to earlier debriefs, from the scope evaluation: the interactive tools panel stays stale after an install as it did before the branch (the performance debrief says empty), and the command palette lists no recent or favourite tools after an invalidate until the first tool search.

## Forward merge

`dev`'s store also tracks `allToolsLoaded` and missing-tool requests, which `invalidate()` must reset there. `galaxy_ui_driver` carries that version, but it predates the two guards added here. On `dev`, drop `allToolsDropped` in favour of `allToolsLoaded`, and send the all-tools request through `fetchCurrent`, clearing any in-flight `allToolsRequest`. `dev` already has `admin.toolshed.installed_only` and `upgrade_notification` selectors for its own markup; keep those and take this branch's version of the test.
