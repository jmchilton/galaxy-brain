# Review of galaxyproject/galaxy#25288

- Profile: `default`
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: 46187b7220c2f4e33546753ebe91ff45fd7c4e65

## Verdict

Good to merge after small changes; no P1s. The fix works for the outputs tab: the scroller's child there is a flex item that grows with its content, so observing it catches sibling loads. Cleanup on unmount, timeout and re-expand is right. Reading review only; nothing was run.

## Findings

### P2 1: Keys pressed outside the scroller don't stop the re-alignment

`keepAligned` listens for user input on the nearest `overflow-y: auto|scroll` ancestor. After opening a URL, focus is on `<body>`, so `keydown` never reaches that element. Ctrl+F, Tab, or PageDown won't stop it, and the next resize within 3 seconds pulls the view back. The PR description says a key action stops it.

Wheel, touch and mouse have the same gap when the matched ancestor isn't the element that really scrolls: `.tab-content-container` always has `overflow-auto`, even when its height is unconstrained.

Suggested fix: listen on `window` with `{ capture: true, passive: true }`. Dispatch `keydown` on `document.body` in the test; it currently only sends `wheel` to the scroller.

### P3 1: Alignment continues after the item stops being the target

The `props.expanded` watcher resets `scrollPending` but doesn't call `stopAligning`. If the URL target moves within 3 seconds without input inside the scroller (browser Back, for example), the old item keeps scrolling itself into view. If another output became the target, both run at once.

Suggested fix: call `stopAligning?.()` in the watcher when `value` is not true. `stopAligning` must then be declared above that watcher, which is `immediate`. The "expanded again" test would expect `disconnect` after the collapse.

### P3 2: Move this to a composable built on VueUse

About 30 lines of scroll handling go into a general item component, with hand-managed listeners, timer and observer. The file already uses VueUse, and `useResizeObserver` / `useEventListener` are used elsewhere in the client (`CommandPalette/useScrollEdges.ts`). They handle cleanup and the missing-`ResizeObserver` guard.

`WorkflowInvocationSteps.vue:134` also scrolls a URL target once while steps load around it, so it looks open to the same race (not reproduced) and could share the composable.

VueUse helpers only clean up automatically when called in setup, so pass them a ref for the active target rather than calling them from the async watcher.
