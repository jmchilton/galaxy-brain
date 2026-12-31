# Debrief

Prepared 2026-12-31 against dev `e5a2d71a4f2`. One subagent review round.

## Recommendation

Post it, as an enhancement. It is small, but it changes a deliberate default, so the panel's owners should get to weigh in. No duplicate found in open or closed issues.

## Verified

- Mounted `ToolPanel` in a scratch vitest: a no-match search and `#favorites` with no favorites both leave the full panel under "No results found", in the main and workflow editor panels. So does removing the last favorite with the filter on. "My Tools" shows no rows.
- usegalaxy.org (26.2.rc1), anonymous, search `zzqqxxnomatch`: the alert, with all 79 panel rows still listed. [Screenshot](usegalaxy_org_no_results.png).
- History: 23.1 has the same fallback. `ToolBox.vue` still has the comment "If not searching or no results, we show all tools" (2023). "My Tools" (#21600, 26.1) returns an empty list.
- Fix: a first version keyed on `queryFinished` passed all 256 tests under `components/Panels`. Review found it flashes the full toolbox while a no-match search is edited. The version in the proposal, recorded in `onResults`, passed the repro, `ToolBox` and `ToolPanel` tests only.

## Changed from raw

- Raw asked whether this is intended. It was, so it is labelled an enhancement and the proposal says so.
- Raw limited it to the default view by reading; the workflow editor is confirmed too.
- Left out the duplicate `favorite-tool` DOM ids. The code confirms them (`ToolFavoriteButton.vue` uses the shared action id), but it is a separate problem, small enough to fix PR-first.

## Left over

- The screenshot isn't in the proposal, since the filing script posts text only. It can be dragged into the issue after posting.
- From reading only: favorites that aren't available in the current panel count as results, so they probably give an empty list with no alert.
