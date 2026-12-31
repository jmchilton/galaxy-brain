# Component - Client Application Shell and Activity Bar

Document the client's application shell: the `#columns` layout shared by `client/src/entry/analysis/modules/Analysis.vue`, the workflow editor `Workflow/Editor/Index.vue` and `Common/PublishedItem.vue`; `ActivityBar.vue` and its side panels; the scoped `useActivityStore(scope)` (`defineScopedStore`, the `default` and `workflow-editor` scopes, `toggledSideBar`/`isSideBarOpen`/`closeSideBar`, user-scoped local storage and when it loads); `activitySetup.ts` registration; `FlexPanel.vue` (side, resize, collapse, `initiallyShown`); `usePanels`/`showPanels`; and how `CenterFrame` and `router-view` share `#center`. Cover the responsive layer from galaxyproject/galaxy#25498, marked proposed if it hasn't merged: `_breakpoints.scss` mixins (`compact-viewport`, `short-viewport`, `tall-viewport`), `useCompactViewport`/`COMPACT_VIEWPORT_QUERY`, `useCompactShell` with `compactShell.scss`, the one-overlay-at-a-time rule, `useCollapsibleSearch` with `SearchToggle.vue`, and the touch-target mixins in `client/packages/ui/src/styles/_touch-target.scss` with `compactTouch.scss`. Leave out individual activity panel contents, ChatGXY specifics (see [[Component - Agents UX]]) and the workflow editor canvas (see the workflow graph canvas request).

## Why

Reviewing the phone layout needed the shell, activity store and FlexPanel baseline, and nothing in `vault/research/` covers them beyond ChatGXY's activity registration. Every future layout, panel or responsive change goes through these pieces.

## Requested by

- vault/repositories/galaxy/reviews/active/25498: `learning_galaxy` review needed the shell/activity-bar baseline and the new compact-shell and breakpoint contract
- vault/repositories/galaxy/branches/active/selenium_activity_bar_tests/: E2E tests of customizing the bar; needs the More panel (`ActivitySettings.vue`: `optional`/`visible`/`mutable`, search, hide and show, availability gates), drag reorder, how `activityStore.sync` persists and restores the list, what anonymous users get, and the test selectors on bar and masthead
