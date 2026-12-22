# Thermo-nuclear code quality review: galaxyproject/galaxy#25498

- Profile: `thermo_review` (`_shared/reviewers/thermo_review.md`)
- Model: Claude Opus 5.5, effort medium
- Reviewed commit: `0825f041a56af21db90d9b60e0ea11751ce6e11a` (base `dev`)
- Scope: structure, reuse and refactoring only. Nothing was run. Decisions listed in the PR's design document (gist 77942a33) are taken as settled: phone layout for the editors, 24 px targets, the magnifier search, stacking tables only in the phone layout, the rail on a phone held sideways, equal-height list-header buttons.

## Overall

The branch makes a lot of local changes in about 60 components, and most of them are small and well commented. Some of it is good structure: `useCompactViewport` is one place for the breakpoint in scripts, `PublishedItemAbout.vue` is a clean extraction, `effectiveOutputExtensions` takes duplicated logic out of `NodeOutput.vue`, and the `Choice`-with-`toggle` model in `ConnectionMenu.vue` is simpler than the `InputObject` round trip it replaces.

The structural problem is that the phone layout has no layer of its own. The same few ideas recur across the diff: an overlay that covers the centre panel, a bottom sheet, a tap that is not a drag, a page that scrolls instead of an inner scroller, a sticky footer, and a short label in place of a long one. Each component implements these by hand, usually as CSS overrides of other components' internals (`:deep`, `!important`, 45 added `!important`s) or as `isCompact` branches. This works and is well explained, but every later phone fix will touch many files. A few shared pieces would remove most of that repetition.

## Findings

### P2 1: the "one overlay at a time" rule is spread across watchers; `Index.vue` takes the step-editing mode inline

The phone shell rule is that one panel at a time covers the centre panel or the canvas. That rule is not a piece of state. Separate watchers in separate files enforce it:

- `useCompactShell.ts` closes the panels when the viewport changes, when the user is known, and on navigation.
- `Analysis.vue` adds `toggleCompactHistory()`, which closes the activity side bar before it opens history, and a `watch(activityStore.isSideBarOpen)`, which closes history when the side bar opens.
- `Workflow/Editor/Index.vue` adds a `watch(editorActivityStore.isSideBarOpen)` that clears `activeNodeId`, a `watch(activeNodeId)` that resets `stepFormOpen` and calls `showCanvas()`, and `showCanvas()` calls in `onHighlightRegion`, `onScrollTo`, `copyIntoWorkflow` and `insertStep`. It also adds an `if (!isCompact)` branch in `insertStep` and three computeds (`showStepForm`, `showStepActionBar`, `isLandscape`) that combine `isCompact`, `stepFormOpen`, `activeStep` and `readmeActive`.

Each watcher reacts to another watcher's side effects. "History open" is read back from `historyPanel.value?.show` through a component ref. Adding another overlay (chat, a third panel) means adding more cross-watchers in every shell.

`Index.vue` was already 1753 lines and is now 1869. About 120 of the new lines (`stepFormOpen`, `showStepForm`, `showStepActionBar`, `openStepForm`, `closeStepForm`, `revealBesideStepForm` with its geometry, `showCanvas`) are one feature, the phone step-editing mode, written inline in the editor's busiest file.

**Suggested restructuring.** Have `useCompactShell` own one piece of state: `overlay: Ref<null | "activity" | "history" | …>`, with `open(kind)` and `close()`. Opening one overlay closes the others by construction. Route changes and "canvas has something new" both become `close()`. The activity store and the history `FlexPanel` would follow that state instead of watching each other. Then move the editor's phone mode into `Workflow/Editor/composables/useCompactStepEditing.ts`, which takes `activeStep`, `transform` and the graph element and returns `showStepForm`, `showStepActionBar`, `openStepForm` and `closeStepForm`. `Index.vue` would keep only the bindings. Most of the cross-watchers would then go away.

### P2 2: tap and swipe detection is written three times, twice on the same row

- `composables/useRowTap.ts` tells a tap from a drag with `tapMovementThreshold = 9`.
- `NodeOutput.vue` uses `useRowTap` for the row. It also adds its own `tapMovementThreshold = 9`, `pointerDownPosition`, `tappedByTouch`, `onPointerDown`, `onPointerUp` and `onClick` for the terminal, plus an `onRowClick` wrapper so the row's tap ignores clicks on the terminal. That gives two tap state machines on one element tree, with a hand-written exclusion between them.
- `NodeInspector.vue` adds a third pointer machine for the sheet handle (`swipeThreshold = 24`, `handlePressedAt`, `swiped`).

**Suggested fix.** Give `useRowTap` an option for the pointer type (touch and pen only), or make it a general `useTap(el, { pointerTypes })`. Use it for both the terminal and the row in `NodeOutput.vue`. The terminal's own handlers and `onRowClick` then go away; `useRowTap` already skips clickable descendants through `isClickable`. A small `useSwipe` from the same module, or `@vueuse/core`'s `useSwipe`, covers the handle. The tap threshold then lives in one place.

### P2 3: the bottom sheet is built three times with no shared component

- `ConnectionMenu.vue`: `<Teleport to="body" :disabled="!isCompact">`, `position: fixed` at the bottom, `max-height: 60vh`, a sticky heading with a close button.
- `NodeInspector.vue`: a sheet with a drag handle, expand and collapse, a landscape side-sheet variant, and expand on focus while typing. Its sizes come from `modules/stepFormSheet.ts`, and `Index.vue` reads the same constants to pan the canvas. The geometry is therefore shared between a component's CSS variables and its parent's panning code.
- `TextEditor.vue` and `MarkdownEditor.vue`: the toolbox `FlexPanel` is restyled from outside into a covering overlay. `openToolBox()` is exposed through `defineExpose` and called through a template ref from `MarkdownEditor`.

**Suggested fix.** Add one sheet component (for example `Common/BottomSheet.vue`) with the teleport, the fixed placement, the heading and close row, and an optional handle with expand, collapse and swipe. It should expose its covered fraction so the editor can compute the free part of the canvas from the sheet itself rather than from a separate constants module. `ConnectionMenu` and `NodeInspector` then become content in a sheet. The Markdown toolbox is the same thing as the shell overlay; see P2 4.

### P2 4: the compact shell styles `ActivityBar` and `FlexPanel` internals from a global stylesheet

`style/scss/compactShell.scss` targets internal selectors of other components: `.activity-bar .nav > div` ("the draggable list of activities"), `.activity-bar-header`, `.activity-bar-separator`, `.popper-element`, `.activity-item`, `.nav-title`, and `.flex-panel::after`, `.drag-handle`, `.collapse-button` and `.flex-panel-closed`. It uses `!important` to win against those components' own styles. If someone renames one of those components' private classes, the phone layout breaks without any error.

The same overlay is then rebuilt elsewhere:

- `TextEditor.vue` reproduces the `.flex-panel` overlay rules locally, with `bottom: 0 !important` to undo the shell's inset.
- `Analysis.vue` places the History button with `position: absolute` over the activity bar, and makes room for it by adding `padding-right` or `padding-bottom` to `.activity-bar-container` through `:deep`.

**Suggested restructuring.** Make the layout modes properties of the components that own the markup:

- `ActivityBar` gets an `orientation` (`"vertical" | "horizontal"`), or a compact mode, plus a trailing slot for pinned items. The History button then becomes a pinned item, not an absolutely positioned overlay.
- `FlexPanel` gets an `overlay` mode (cover the container, no drag handle, nothing rendered when closed). `TextEditor` and the shells turn it on rather than overriding it.

`compactShell.scss` would then shrink to the shell's own grid and its inset custom properties. The `TextEditor` copy and the `Analysis.vue` padding workaround would go away.

### P2 5: "the whole page scrolls" and the sticky list footer are copied into about nine components

The same block repeats in each component: `height: auto !important`, `overflow: visible !important`, `flex: none`, and usually a `:deep` into a child's scroller.

- `HistoryPanel.vue` and `CollectionPanel.vue` both override `:deep(.listing-layout)`.
- `HistoryView.vue` overrides `:deep(.history-layout)` and `:deep(.dataset-collection-panel)`.
- `HistoryList.vue`, `WorkflowList.vue`, `DatasetList.vue`, `DatasetView.vue`, `WorkflowInvocationState.vue` and `WorkflowRunFormSimple.vue` each have their own copy.

The sticky footer is about 40 lines duplicated between `HistoryList.vue` and `WorkflowList.vue`, including the `short-viewport` variant that keeps the footer only while it holds bulk actions. `GridList.vue` has a third version of that short-viewport rule. `--center-scroll-padding` is an unstated contract between `Analysis.vue` and the `HistoryPanel` sticky offset.

**Suggested fix.** Add shared SCSS mixins next to the breakpoint mixins, for example `compact-page-scroll` and `compact-sticky-list-footer($bulk-actions-selector)`. Let `ListingLayout.vue` own a "scroll with the page" mode instead of having its parents override `.listing-layout`.

Worth checking by the bug reviewer (not hunted here): `ListingLayout` scrolls its own root, through `scrollTo`, its `scroll` emit and `offset`. When its overflow becomes `visible`, those calls hit an element that no longer scrolls. HID jumps and keeping the scroll position may then do nothing on phones.

### P3 1: short and long labels are switched by hand about twelve times, with inconsistent i18n and ARIA

`isCompact ? "<short>" : "<long>"` appears in:

- `HistoryList.vue` (four tabs and "Deleted"), not localized.
- `WorkflowList.vue` ("Deleted", "Bookmarked"), localized.
- `WorkflowListTabs.vue`, through a new `shortLabel` field.
- `ToolsList.vue`, `ToolsListSectionFilters.vue` and `ToolsListTagFilter.vue`.

The long label is kept as `aria-label` on a plain `<span>`. Assistive technology mostly ignores `aria-label` on an element with the generic role, so the long name is probably not announced.

`WorkflowListTabs`' `{ label, shortLabel }` is the right model. Use one small component or helper (for example `<AdaptiveLabel :label :short-label />`) that localizes both labels and exposes the long one correctly, such as visually hidden text. Use the same tab-definition shape in `HistoryList.vue`.

### P3 2: breakpoint, touch and orientation constants are defined in several places

- The compact width appears as `COMPACT_VIEWPORT_QUERY` (TS), the `compact-viewport` mixin, `$compact-viewport-max` in `packages/ui/src/styles/_touch-target.scss`, and a literal `@media (max-width: 767.98px)` in `GDropdown.vue`.
- The 24 px target is written as a literal in `GDropdown.vue`, `ToolsListCard.vue` (twice), `Masthead.vue` and `compactTouch.scss`, instead of using the `touch-target` mixin or `$touch-target-min`.
- The touch-device query `(hover: none) and (pointer: coarse)` is written in both `usePdfViewer.ts` and `compactTouch.scss`.
- The editor uses a raw `(orientation: landscape)` in `Index.vue` (`useMediaQuery`), `NodeInspector.vue` and `StepActionBar.vue`. It does not use the `short-viewport` and `tall-viewport` vocabulary that `_breakpoints.scss` defines for "a phone on its side", so the editor and the shell can disagree about which layout a sideways phone has.

**Suggested fix.** Use the mixin in `GDropdown`, use `touch-target` in the client files, add the touch query to the `useCompactViewport` module (`useTouchDevice`) and to `_breakpoints.scss`, and use one landscape definition.

### P3 3: `useCollapsibleSearch` needs repeated wiring at each call site, and finds the input by guesswork

Each of the six call sites (`HistoryPanel`, `HistoryList`, `WorkflowList`, `WorkflowPanel`, `GridList`, `DatasetList`) repeats the same setup:

- a template ref and `v-show="searchVisible"`;
- the `collapsible-search-group` and `collapsible-search-field` classes;
- a `SearchToggle` with `:pressed`, `:active` and `@toggle`.

`HistoryCounter` takes three new props and an emit only to pass these through. `GridList` exposes four values through `defineExpose` for whoever embeds it.

`searchInput()` accepts "an element or a component with `$el`" and calls `querySelector("input")` on it. That duck typing ties the composable to the field's internal markup.

**Suggested fix.** Return a `toggleProps` object to bind with `v-bind` (`{ pressed, active, onToggle }`) and a `fieldProps` object, so each call site has one binding for the toggle and one for the field. Take an explicit `focus()` callback, or the fields' existing focus method, rather than searching the DOM for an `<input>`. `HistoryCounter` can then take a single `searchToggle` prop object.

### P3 4: callers turn off a shared component's minimap

`Index.vue` passes `:show-minimap="!isCompact"`, and `InvocationGraph.vue` passes `props.showMinimap && !isCompact`. If the minimap never shows on a phone, `WorkflowGraph` should decide that itself, so a future caller doesn't have to repeat the rule. The same applies to `:stacked="isCompact ? 'sm' : false"`, repeated in `DatasetList`, `LibrariesList` and `LibraryFolder`. A named helper or a `GTable` option such as `stacked="compact"` would state the decision the gist records once, instead of three times.

### P3 5 (optional): a `mobile: bool` flag is passed through five Python signatures

`mobile` is added to `ConfiguredDriver`, `get_local_driver`, `get_remote_driver` and `get_playwright_driver`, and to `get_configured_driver` in `framework.py`. Three module constants and a repeated `NotImplementedError(MOBILE_UNSUPPORTED_MESSAGE % browser)` support it. A small frozen dataclass (for example `DeviceEmulation(width, height, scale, touch)`) passed as `emulation: Optional[DeviceEmulation]` would hold the Pixel 7 numbers in one place and build both the Selenium and the Playwright options. It would also leave room for a tablet profile without another boolean. This is optional; the current version is readable.

## File size

No file crosses 1000 lines because of this PR. `Workflow/Editor/Index.vue` (1753 to 1869) was already far past it and grows by one self-contained feature; see P2 1 for the extraction. `FormData.vue` (1475 to 1499), `GCard.vue` (1201 to 1221) and `GTable.vue` were already over the threshold and grow only a little.

No follow-up refactor issue file was written: the base is `dev`, so the refactorings above fit in this PR or a direct follow-up.
