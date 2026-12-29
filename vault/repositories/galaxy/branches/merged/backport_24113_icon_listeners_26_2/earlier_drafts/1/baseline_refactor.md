Run via Fable 5.2 (claude-fable-5-2) at low effort.

No refactoring of the base branch was performed.

## Why

Evaluated `git diff origin/release_26.2..HEAD` (5 commits, 13 files, +225/-31) by reading the diff and commit messages only. No tests, builds or linters were run, and the Galaxy worktree was not modified.

The branch contains no behavior-preserving restructuring that could be split out and applied to `release_26.2` ahead of the fix. Every non-test hunk changes behavior:

- `8604b4858a2` (upstream 1ad7732ee8d) sets `FontAwesomeIcon.compatConfig = { MODE: 3 }` in `client/src/compat-config.js`. This is the fix itself: six added lines, with no helper extracted and no code moved.
- `e96d9b69405` and `d94c94c3c93` (upstream 7c288c7f90c, 121add23394) replace `<span>` + clickable `<FontAwesomeIcon>` with icon-only `GButton`s in seven components. They look like markup reshuffles, but they change the rendered DOM, focus order, accessible names and, in `PairedDatasetCellComponent.vue`, the spacing CSS. On 26.2 they also make the click work independently of the first commit, because the handler moves off the icon. That makes them a second form of the fix, not a refactor.
- `a13a026cdf9` (upstream ee420ede36f) moves the click and drop handlers in `BuildFileSetWizard.vue` from the icon to the enclosing anchor. Same reasoning: it changes which element handles the events and repairs the broken click by itself.
- `dd7299d2f62` adds `BuildFileSetWizard.test.ts`. Its commit message says it fails on `release_26.2` without the fix, so it is a regression test and cannot be moved ahead of the fix as a "Baseline tests" commit.

No shared abstraction is introduced either. The `GButton transparent icon-only inline` pattern is repeated at each site and the existing `GButton` is used unchanged.

## Other reasons to leave the history alone

- Commits 1-4 are unmodified `git cherry-pick -x` of the upstream commits with original authorship. Reordering, splitting or rewording them would break the correspondence with dev and make the forward merge harder. That merge already has three known conflicts (`compat-config.js`, `FilterObjectStoreLink.vue`, `ExportLink.test.ts`).
- The target is a stable release branch, where extra preparatory commits add review cost and risk for no gain.

## Not verified

This is a judgement from reading the diff. I did not confirm by running anything that commits 2-4 each fix the click without commit 1; that rests on the coordinator's earlier test results (with only the first commit, the listener test passes and the button tests fail) and on the markup.
