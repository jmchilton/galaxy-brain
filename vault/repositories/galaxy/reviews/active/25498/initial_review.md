# PR #25498 initial review — default profile

- Profile: `default` (`_shared/reviewers/default.md`)
- Model: Claude Opus 5.5, effort medium
- Reviewed commit: `0825f041a56af21db90d9b60e0ea11751ce6e11a`
- Scope: `git diff origin/dev...HEAD` (99 files, +3765/−331). I read the TS/JS logic closely: composables, the workflow editor touch and connection-menu path, the shell, the search toggle, the grids and lists, and the Selenium driver and tests. The SCSS I mostly skimmed.
- I did not re-litigate the design decisions in gist 77942a33: the 24 px targets, search behind a magnifier, tap-to-select in the editor, stacking tables only in the phone layout, the desktop list-header height change, and the TS/SCSS split of the compact breakpoint.

## Summary

Overall the branch is careful. The shell behaviour has one owner, `useCompactShell`. Search collapsing is one composable plus one component (`useCollapsibleSearch` + `SearchToggle`), and every list reuses it. The change-datatype logic for output extensions moved out of `NodeOutput.vue` into `modules/outputExtensions.ts` so the new connection menu can reuse it. Desktop mouse paths are mostly guarded. For example, the new `pointercancel` handling in `useDraggable` does nothing during a native drag, and the synthetic `terminaldrop` fires only on `pointerup`. The unit tests for the new composables and for `Draggable`/`ConnectionMenu` follow RED-GREEN, not coverage padding.

The findings below are a test gap in the main new editor interaction, some duplication of logic that already has a home, and small consistency and accessibility issues. Nothing blocks merge.

The one failing CI check, `Test (3.15)`, is `test_export_history_to_ro_crate`. It failed on a network error, so it is unrelated.

## Findings

### P2 1 — The phone E2E test never exercises the connection sheet, the main new editor interaction

`test_phone_layout.py::test_workflow_editor` covers several steps:

- tap-select
- the step action bar
- the half-height and expanded form
- deselect

It stops before the new connection flow. That flow is: tap an input or output row of the selected step, the `ConnectionMenu` opens as a teleported `.input-choices-sheet`, then connect or disconnect.

This path is the only consumer of the new input-side branch of `ConnectionMenu` (`outputChoices`). It is also the only place the following pieces run together:

- `Node.connectByTap`
- `useRowTap`
- `NodeInput`'s menu
- the `<Teleport to="body" :disabled="!isCompact">`
- the close-on-toggle behaviour

`ConnectionMenu.test.ts` tests the menu in isolation, not the wiring.

The test is feasible with the existing framework. `useRowTap` does not filter on pointer type, so a WebDriver click on `[node-label='first_cat'] .node-input` after selecting the step should open the sheet. (The output terminal's own tap does filter `pointerType !== "mouse"`; the row tap does not.) Clicking "Disconnect from output of step 1: …" should then remove the existing `input1 → first_cat` connection. Clicking the row again and choosing "Connect to …" should restore it.

Suggested fix: extend `test_workflow_editor` (or add a sibling test) to:

1. select `first_cat` and click its input row,
2. assert `#input-choices-menu.input-choices-sheet` is visible and lists the connected output,
3. disconnect,
4. assert the connection is gone (and the sheet closed),
5. reconnect through the sheet.

Add the new selectors to `navigation.yml` (see P3 3).

### P3 1 — `ConnectionMenu.outputChoices` reimplements terminal-compatibility logic outside `terminals.ts`

`ConnectionMenu.vue` now builds the list of outputs an input can take. It loops over `stepStore.steps` and each step's `outputs`, builds an output terminal with `effectiveOutputExtensions`, and checks `terminal.canAccept(...)`. This mirrors `BaseOutputTerminal.validInputTerminals()` in `modules/terminals.ts`, which does the same for the other direction.

With the input-side half in a Vue component, the "what can connect to what" rules are split across two layers. The asymmetry also makes the menu's two branches look different: `inputChoices` uses terminal methods, while `outputChoices` builds terminals by hand.

Suggested fix: add `BaseInputTerminal.validOutputTerminals()` to `terminals.ts`, applying `effectiveOutputExtensions` so it carries what a drag would carry. `outputChoices` then maps over it the way `inputChoices` maps over `validInputTerminals()`.

### P3 2 — The output terminal's tap detection duplicates `useRowTap`

`NodeOutput.vue` adds `onPointerDown`, `onPointerUp` and `onClick`, plus its own `tapMovementThreshold = 9`, to detect a touch tap on the terminal. A few lines later the same file uses `useRowTap`, which detects the same thing with the same `tapMovementThreshold = 9` defined again in `composables/useRowTap.ts`.

The only real differences are a `pointerType !== "mouse"` filter and that the terminal hooks `Draggable`'s re-emitted `mousedown`/`mouseup`.

Suggested fix: give `useRowTap` an option such as `pointerTypes` or `touchOnly`, and use it for the terminal as well. That leaves one tap rule and one threshold.

### P3 3 — The new phone tests use inline CSS selectors instead of `navigation.yml`

The history selectors were added to `navigation.yml` (`history_panel.compact_toggle`, `history_panel.search_toggle`). The other selectors in `test_phone_layout.py` are raw strings in the test:

- the editor ones: `[data-description='workflow step action bar']`, `edit selected step`, `deselect step`, `expand step form`, `[node-label='first_cat'] .node-title`
- the page-editor ones: `markdown insert button`, `.flex-panel .toolMenuContainer`, `.flex-panel .activity-panel-heading`
- the workflow-list one: `#workflows-list-header .list-header [data-description='toggle search']`

Galaxy's Selenium convention is to keep selectors in `navigation.yml` so they can be reused and renamed in one place.

Suggested fix: add `workflow_editor.step_action_bar`, `edit_selected_step`, `deselect_step`, `expand_step_form` and `pages.editor.insert_button`, plus a generic search-toggle component. Use them via `self.components`.

### P3 4 — `aria-label` on plain `<span>`s for the short compact labels; the HistoryList short labels aren't localized

The short compact labels keep the long name for assistive tech with `<span aria-label="My Histories">{{ isCompact ? "Mine" : "My Histories" }}</span>`. This pattern appears 8 times, in `HistoryList.vue`, `WorkflowList.vue` and `WorkflowListTabs.vue`.

ARIA 1.2 prohibits `aria-label` on the generic role, and browsers and screen readers handle it inconsistently in name-from-content computation. So the accessible name on a phone may well be the short label, not the long one the markup intends.

The pattern also repeats instead of being a small helper. `WorkflowList` and `WorkflowListTabs` wrap both strings in `localize(...)`, but `HistoryList` uses bare literals ("Mine", "Shared with me", "Deleted", ...).

Suggested fix: put the long name where naming is allowed, either as `aria-label`/`title` on the `GButton` or `BNavItem` link, or as visually hidden text. Alternatively, add a tiny `CompactLabel` component (`long`, `short` props, both localized) and use it in all eight places.

### P3 5 — History panel: ListingLayout's "scroll to top on new query" no longer has a scroller on phones (unverified)

On a compact viewport, `HistoryPanel.vue` makes `.history-layout` the scroller and sets `.listing-layout` to `position: static; height: auto; overflow: visible`. `ListingLayout.vue` still resets the scroll position on a `queryKey` change with `root.value?.scrollTo({ top: 0 })`, and computes `nearTop` from `root.value.scrollTop`. Both now target an element that does not scroll.

So when the filter changes while the panel is scrolled down, for example after tapping a tag on an item far down the list, the panel keeps its outer scroll position instead of returning to the top of the new results.

`WorkflowList.vue` solved the same problem for its own compact layout with `scrollToTop()`, which also resets `listRoot.scrollTop`. The history panel has no equivalent.

Suggested fix: on a `queryKey` change, have `ListingLayout` scroll its nearest scrolling ancestor. A simple option is `root.value?.scrollIntoView({ block: "start" })`, guarded to the case where the list's top is above the viewport. Alternatively, have `HistoryPanel` reset `.history-layout` on filter changes. I did not reproduce this in a browser.

## Notes (not findings)

- The compact breakpoint is defined a third time, as `$compact-viewport-max: 767.98px` in `packages/ui/src/styles/_touch-target.scss`, in addition to the TS query and the client `_breakpoints.scss` mixin. It is commented and is probably forced by the package boundary.
- The touch query `(hover: none) and (pointer: coarse)` is likewise in both `usePdfViewer.ts` and `compactTouch.scss`.
- Collapsing the side panels on a compact viewport writes `"closed"` into the user's local-storage activity state (`activity-store-current-side-bar-<scope>`). A desktop window narrowed below 768 px and widened again therefore loses the open panel. This follows from the gist's "a narrow desktop window gets the phone layout".
- The local Selenium driver still runs `set_window_size(1280, 1000)` for the mobile driver. Chrome's `mobileEmulation` device metrics override it, and the test asserts the 412 px layout, so this is harmless, just slightly misleading.
- There are now several independent "sheet over the content" implementations:
  - `ConnectionMenu`'s `.input-choices-sheet`
  - `NodeInspector`'s compact sheet
  - `TextEditor`'s compact `.flex-panel` overlay
  - the shell's `.flex-panel` overlay in `compactShell.scss`

  A shared bottom-sheet or overlay primitive may be worth extracting if more phone work follows. It's not required for this PR.
