# Implementation debrief

**STATUS: READY.** Backport of [#24113](https://github.com/galaxyproject/galaxy/pull/24113) to `release_26.2`. Head `f7d2a113764`, five commits on base `6724495c325`, pushed to `jmchilton`. No PR. One thing needs John's decision before a PR opens: the repaired swap button reaches an old bug in the paired list builder (below).

```
created .../differential-review/snapshots/20261226T224912Z-hardening-f7d2a1137642.json
  hardening @ f7d2a1137642 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261226T215500Z-implementation-f7d2a1137642:
    commits: 5 same, 0 rebased, 0 changed, 0 new, 0 dropped
    hunks:   20 carried, 0 changed, 0 new, 0 dropped
```

## What the branch is

- Commits 1-4: `git cherry-pick -x` of `1ad7732ee8d`, `7c288c7f90c`, `121add23394`, `ee420ede36f`, with no conflicts. Their patch ids match upstream and the author is mvdbeek.
- Commit 5 (`f7d2a113764`): `BuildFileSetWizard.test.ts`, one test that clicks the workbook upload icon and expects the hidden file input to be clicked. It fails on unmodified 26.2 (`expected "click" to be called 1 times, but got 0 times`) and passes with either commit 1 or commit 4.
- No backport PR existed on 2026-12-26. The 9 icons in 8 files are the full set on 26.2; the branch leaves no FontAwesome tag with a listener.

## Checks

| Check | Result |
|---|---|
| Branch's four test files | 7 of 7 pass. With `release_26.2` code under them, 5 of 7 fail |
| Full client unit suite, 2 workers | First run under load 20-30: 5514 passed, 26 failed in 9 files, 4 files never started; 21 of the failures were timeouts. Those 13 files rerun at lower load: 122 of 122 pass |
| HistoryFilters test | About 0.5 s on the branch and on `release_26.2` sources, twice each. The 5 s timeout John saw was load |
| `pnpm type-check` and the `galaxy-ui` type check | Pass, with CI's `--max-old-space-size=4096`. Without it `vue-tsc` runs out of heap |
| ESLint (`src`, `packages/ui/src`) and Prettier | Pass |
| Fork CI at `f7d2a113764` | Client Unit Testing passed. Client linting, Playwright, Integration Selenium, Toolshed, first startup and macOS startup were still queued when this was written |

`make format` and mypy were not run: the branch changes no Python.

## Real browser

Headless Chromium against this worktree's own Galaxy and Vite, at `f7d2a113764`. Screenshots are listed in [screenshot_debrief.md](screenshot_debrief.md).

| Control | Result |
|---|---|
| Workbook upload icon, mouse click | Opens the file chooser; the chosen workbook lands on the rule builder with its mappings |
| Workbook upload icon, Enter key on the link | Opens the file chooser |
| Workbook upload icon, drag over and drop | Highlights while dragging; a dropped `.xlsx` lands on the rule builder. The drag events were dispatched from script, not a real mouse drag |
| Paired list builder, Unpair | The pair becomes two unpaired rows |
| Paired list builder, Remove | The row is removed |
| Paired list builder, Swap | The handler runs, but see below |
| Dataset details, Copy URI | The URI is on the clipboard |

Not tried in a browser: the history export copy button (covered by `ExportLink.test.ts`), the object store filter's remove button, and Hide Attribute in the person and organization forms.

## For John to decide

- **Swap in the paired list builder is broken past the click.** After Swap the row shows no change. Unpair after Swap then adds two unpaired rows and leaves the pair in place, and Remove after Swap does nothing. The cause is in `PairedOrUnpairedListCollectionCreator.vue`: `onSwap` exchanges forward and reverse in place, the row keeps the id built from the old forward dataset, and `onRemove` looks the row up by the new one. `dev` has the same code and so does `release_26.1`. On 26.2 today the swap icon does nothing, so this branch makes the bug reachable. Options: ship the backport as is and fix swap on `dev` separately; fix swap first; or hold the backport until the fix can go with it.
- **Three smaller bugs behind the workbook icon**, all the same on `dev`: a workbook with headers and no rows leaves the rule builder blank (seen in the browser); a second workbook uploaded from the rule builder step keeps the first one's mapping (read, not run); a rejected drop leaves the icon highlighted (read, not run). Details in [codex_review.md](codex_review.md).
- **Commits 2-4 change how 8 icons look** (button padding and focus rings) on a stable branch. Commit 1 alone restores every listener. The scope evaluation recommends keeping the whole PR, as agreed on #24113.

## Merge forward

Merging into `dev` at `7a37cb6d63d` adds conflicts in `client/src/compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`; keep `dev`'s side. The new test file does not exist on `dev` and merges cleanly. It was not run on `dev`.

## Hardening

[Review](subagents/normal_review.md), [code quality](thermo_nuclear_review.md), [test challenges](test_challenges_debrief.md), [baseline refactor](baseline_refactor.md) and [scope evaluation](scope_evaluation.md) asked for no change to commits 1-4. The code quality review's three suggestions for the new test were applied. Codex could not read the tree in its sandbox, so it reviewed the pasted diff and GitHub. The E2E polish and performance steps don't apply: the branch adds no E2E test and changes no query or fetching code.

Follow-ups for `dev` that came out of the reviews are listed in [thermo_nuclear_review.md](thermo_nuclear_review.md) (B1-B7).
