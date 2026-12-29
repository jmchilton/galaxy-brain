# Debrief: new_report_reload_overwrites_typing

## Research

- Source: `raw.md`, from the `field_guides` agent (browser evidence on `dev` `45e37b0e79c1` + #25498).
- dev sha for the code reading and the test: `cf8586b5346` (fresh `origin/dev`).
- Scratch worktree: `~/.cache/gx-issues-scratch/report_race_wt` (sparse: `client/` plus a few `lib/` directories, `node_modules` linked from `vitest_readability`). The red test is left there, untracked: `client/src/components/PageEditor/HistoryPageViewDoubleLoad.test.ts`. Remove with `git worktree remove` when done.
- **The gap `raw.md` left open, which two callers make the two GETs, is answered.** Both come from `PageEditorView`'s `onMounted`. `HistoryPageView` renders the editor on its first render, then its own `onMounted` calls `loadPages`, `isLoadingList` goes true, and the template's first branch (the list-loading alert) replaces the editor. When the list answers, the editor is mounted again. Checked with temporary `console.log` lines in the mount and unmount hooks: mounted, unmounted, mounted. The `pageId` watcher is not involved.
- This widens the issue: it is every open of `/histories/:historyId/pages/:pageId` (history notebooks and invocation reports, new or existing), not only new reports. `field_guides` then confirmed it in a browser on 8263: existing report lost text in 3 of 4 runs with the first GET held and 2 of 2 with the second; existing history notebook 2 of 2 and 2 of 2; with nothing held, kept in 5 of 5 and 9 of 9. Every open made two GETs. The title and opener were rewritten for the wider scope. The record's directory name still says "new report".
- Repro: vitest with the real `HistoryPageView`, `PageEditorView` and store, API mocked with held answers. Red on dev: 2 GETs instead of 1, text replaced, `isDirty` false.
- Origin: `HistoryPageView.vue` and the alert-before-editor template come from commit `4afd63a9a9b`, #22361 (26.1). `release_26.1` and `release_26.2` have the same template branches and an identical `loadPageById`. `release_26.0` has no `HistoryPageView`.
- Duplicates: none. Nearest is #23286 (merged, fixes #23161), a different loss: changes dropped when going to the preview, fixed with a save-changes modal. Queries are listed under the review round.

## Review round (subagent)

- Reran the test: red with the same three failures.
- Confirmed the mechanism and the existing-page claim from the code (`Analysis.vue` keys `<router-view>` on the full path, so the view mounts fresh on every visit).
- **Fixed a wrong claim of mine:** "fixing only the store would keep the text". A superseded-request counter doesn't help when the first answer lands before the second request starts, which is the normal order without a delay. The single mount is the essential half of the fix and the counter is hardening. The Proposed Approach and the alternatives now say so.
- Tightened the #25498 and release wording.
- Duplicate search, about 25 phrasings with `gh search issues --include-prs` (notebook/report/page editor loses text, double load, race, remount, `loadPageById`, `isLoadingList`, `HistoryPageView`, `PageEditorView`, `pageEditorStore`, `clearCurrentPage`) and open PRs: nothing that covers or fixes this. #24225 (open, WIP) only adds a saving flag to `PageEditorView.vue`.
- After the review I added the browser results for existing pages. That table was not reviewed by the subagent.

## Leftover

- Not run in a browser on plain `dev` or on 26.1/26.2. The vitest is on plain `dev`.
- Not checked: the standalone editor at `/pages/editor`, and the cell editor (only text mode was typed into).
- How often real users hit it is unknown. On a fast local server it needs a held request; the one unprovoked loss was a script on a busy machine. A slow `GET /api/pages/{id}` widens the window to the length of that request.
- Whether a message appears on screen in the lost runs for existing pages wasn't looked at. For a new report there was none.
- Backport target, if fixed: 26.1.
