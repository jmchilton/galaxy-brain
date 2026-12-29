# Refactor attempt: round 1 P2 3 (one-panel-at-a-time rule, phone step mode)

- Profile: refactor attempt
- Model: Claude Opus 5.5, effort medium
- Base: `c4f3ca9ef51` (PR head `1ba3d60718f` + round 1 review commits)
- Commit: `c5703ab711a` on `pr_25498_r1_p2_3_attempt` (worktree `~/projects/worktrees/galaxy/pr/25498_attempts/p2_3`, not pushed)

Nothing was run: no Vitest, no type check, no Selenium. The worktree has no `node_modules`. The only tool run was Prettier `--check`, using another checkout's binary, and it passed.

## What the refactor does

`useCompactShell(panels, activityBarId)` now takes a list of `CompactPanel`s, `{ shows, close, keep? }`, and registers the activity bar's side panel as the first one. The shell enforces the rule itself:

- One generic sync watcher per panel closes the other panels when that panel opens. "Opens" means `shows()` becomes truthy or changes: for the side bar it returns `toggledSideBar`, so switching activities counts as opening.
- `uncoverCenter(fromPath?)` runs on viewport change and on route change, and shells can call it. It closes every panel whose `keep(fromPath)` is not true.
- `router-push` closes every panel except the ones that opened in the current tick. That generalizes the old `sideBarJustOpened` flag from the side bar to every panel.

`Analysis.vue` declares the history panel and the docked chat; the docked chat's `keep` holds the `/galaxyai` exception. The workflow editor declares the selected step with `keep: () => true`, and its `close` carries the `reportActive` guard. The editor's phone step mode moves to `Workflow/Editor/composables/useCompactStepEditing.ts`, which owns `stepFormOpen`, `showStepForm`, `showStepActionBar`, `openStepForm`, `closeStepForm` and `revealBesideStepForm`.

## Before / after

| Measure | Before (`c4f3ca9ef51`) | After (`c5703ab711a`) |
|---|---|---|
| `useCompactShell.ts` watchers | 3 (viewport, route, sync `toggledSideBar` flag) + `router-push` | 2 + one generic sync watcher per declared panel + `router-push` |
| `Analysis.vue` watchers the PR adds | 5 (side bar opened, docked chat opened, bottom chat, two for history when wide) | 3 (bottom chat, two for history when wide) |
| `Analysis.vue` helpers for the overlay rule | `closeDockedChat`, `uncoverCenter`, `closeCompactPanels(fromPath)`, and a `toggleCompactHistory` that closes the others by hand | a one-line `toggleCompactHistory` |
| `Index.vue` overlay watchers | 2 (side bar opened → deselect; `activeNodeId` → `showCanvas()`) | 0 |
| Cross-component reactive couplings for the rule | Analysis and Index each watch `activityStore.isSideBarOpen`; the shell calls back into Analysis's `closePanels(fromPath)` | none: shells declare panels, the shell reads and closes them |
| Places that know "opening one closes the others" | shell (navigation half), Analysis (2 watchers + toggle), Index (2 watchers) | `useCompactShell` only |
| `Index.vue` lines | 1869 | 1801 |
| `Analysis.vue` lines | 347 | 311 |
| New modules | none | `useCompactStepEditing.ts` (114 lines) |

Total: +233/-190 across 5 files.

**Single source of truth.** The *rule* now has one owner. The *state* does not. Whether a panel is open still lives in `activityStore.toggledSideBar`, in `chatStore.chatVisible`/`chatLocation`, and in `FlexPanel`'s internal `show`, which is still read through the `historyPanel` component ref. The finding proposed one `overlay` enum ref with open and close actions. That cannot be done cleanly here: `ActivityBar`, `GalaxyAI` and the chat controls write those stores directly, and the desktop layout depends on them. A real single ref would mean routing every writer through the shell, or making the stores derive from it. So this is a registry over the existing state, not a replacement for it. That is still the right size: the shells stop reacting to each other, and adding a panel or an exception is one declaration rather than another cross-watcher.

**Encapsulation and readability.** `Analysis.vue` reads as a list of panels and their exceptions. `Index.vue` loses the two watchers and roughly 90 lines of phone step mode (68 net). Its compact shell call now sits next to `activeStep`, where the selection it declares is defined. `useCompactStepEditing` has a narrow, typed interface: refs in, and two computeds plus two actions out. The canvas is typed structurally (`$el`, `panBy`), not as the `WorkflowGraph` component.

## What got worse or more complex

- The exclusivity watchers are now `flush: "sync"`; before, they were pre-flush component watchers. The closing happens inside the setter that opened the panel. When two panels open in one tick, the last one wins. Before, the side bar watcher ran first, and depending on the order both could end up closed or both open. This is more predictable, but it is a timing change.
- `CompactPanel.shows: () => unknown`, with `null`/`undefined`/`false` meaning closed, is a loose type. It has to be, so that the side bar can report *which* activity it shows and the editor can report step id `0`, but it is less obvious than a boolean.
- The editor's selected step is a panel for exclusivity, but `keep: () => true` exempts it from navigation and canvas uncovering. That reproduces the old behaviour exactly, but it is a slightly odd shape.
- The bottom-docked chat stays a shell-specific watcher with its own `covered` expression (side bar or history). It is not a covering panel, so it does not fit the registry. Using a generic "anything open" would wrongly count the right-docked chat.
- History state is still read from `FlexPanel` through a component ref. Fixing that needs a `v-model:show` on `FlexPanel`, which overlaps P2 4's `FlexPanel` API change and was left alone.

## Behaviour risk

Intended to be unchanged: panels start closed on a phone; one panel at a time across the side bar, history and the right-docked chat; panels close on route change, on viewport becoming compact, and on `router-push` of the current route; a side panel opened together with a push of its own route (Interactive Tools, Multiview) stays; switching activities counts as opening (covered by a new test step); the chat docked from `/galaxyai` stays; the bottom chat toggled under a panel uncovers it and is kept; the history-when-wide and upright-tablet logic is untouched; local storage is untouched (`usePanelState` is not modified); the editor's selection is not dropped by navigation or `showCanvas()`; the report panel does not deselect.

Deliberate or incidental differences:

1. On a phone, opening history by any route (HistoryIndex `@show(true)`, `FlexPanel`'s closed button) now closes the other panels. Before, only the bottom History toggle did. In practice only the toggle is reachable on a phone.
2. A docked chat that opens in the same tick as a `router-push` is kept even when the current route is not `/galaxyai`. Before, only `/galaxyai` kept it. Docking happens from `/galaxyai`, so this should not show.
3. In the editor, switching the side bar from the report to another activity now deselects a step selected under the report. Before, the step stayed selected under the new panel, which broke the one-at-a-time rule.
4. Exclusivity is synchronous (see above).

Needs a run to confirm:

- `client/src/entry/analysis/modules/Analysis.test.ts`: all existing cases, plus the new "another activity's panel in its place" step. Written but not run.
- `lib/galaxy_test/selenium/test_phone_layout.py` on a phone viewport, especially:
  - the history/tool panel/chat exclusivity tests
  - the duplicate-route push test
  - the editor step action bar and form tests
  - the local-storage-left-alone test, which should hold because `usePanelState` and the stores are untouched
- A device or E2E check that the Interactive Tools and Multiview side panels stay open after their route push.
- A device or E2E check that the editor's step selection survives a save, which restores `activeNodeId` and now closes the side bar synchronously, as `showCanvas()` did before.
- `vue-tsc`: `Readonly<Ref<WorkflowCanvas | null>>` accepting `Ref<InstanceType<typeof WorkflowGraph> | null>` and `Ref<Step | null | undefined>` accepting `activeStep` are believed correct but were not checked.

## Recommendation

**Adopt**, after `Analysis.test.ts`, `vue-tsc` and `test_phone_layout.py` pass on the branch. The attempt does what the finding asked of the rule: one owner, no cross-watchers between shells, and a new panel or exception is a declaration. It also takes the step mode out of `Index.vue` behind a small typed interface. It does not deliver the literal single `overlay` ref. The finding text should say "one owner of the rule" rather than "one piece of state", because the stores and `FlexPanel` still hold the open/closed state, and only routing all their writers through the shell would change that.

### Fix text if adopted

Moved the rule into `useCompactShell`: a shell now passes its panels as `{ shows, close, keep? }`, and the side bar is registered automatically. The composable closes the other panels when one opens, closes them on viewport change, route change and `router-push` (keeping a panel that opened in the same tick, which replaces `sideBarJustOpened`), and honours each panel's `keep`, which is where the `/galaxyai` docked-chat exception and the editor's "navigation keeps the selection" now live. `Analysis.vue` drops its side-bar, docked-chat and close-by-hand logic. `Workflow/Editor/Index.vue` drops both overlay watchers and moves the phone step mode into `composables/useCompactStepEditing.ts` (1869 → 1801 lines). `Analysis.test.ts` gains a step for switching activities along with a push. Not run.
