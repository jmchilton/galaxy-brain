# Test challenges review: PR #25498 (phone layout)

Profile: gx_test_challenger. Model: Claude Opus 5.5, effort medium. Reviewed commit `0825f041a56af21db90d9b60e0ea11751ce6e11a`.

Detailed analysis and test plan: [test_challenges_debrief.md](test_challenges_debrief.md).

The `mobile_viewport` framework flag is a good reusable addition, and the six phone E2E tests check what users see: the center panel fills the screen, side panels cover what is under them, and the editor form covers the right share of the canvas. The gaps are in the workflow editor's headline touch features, which only jsdom tests cover.

## P2 1: No E2E coverage for connecting steps on a phone (connection sheet, action bar)

`test_workflow_editor` selects a step, opens and expands its form and deselects it. It never makes or removes a connection, and it never uses Duplicate or Delete. The PR's main editor claims are that a tap on an input or output row of the selected step opens a sheet of possible connections, and that the bar under the canvas has Edit, Duplicate and Delete. These are click-only flows, so they run on both backends:

- Tap the `cat1` step, tap its `input1` row, wait for the ConnectionMenu sheet and choose "Disconnect from output of step 1: …". Assert that `workflow_editor.connector_for(...)` is gone, then choose "Connect to …" and assert that it is back. Save, and check the connection through `workflow_populator.download_workflow`.
- Click "duplicate selected step" and assert that a second `cat1` node appears. Click "delete selected step" and assert that the node is removed.

`ConnectionMenu.test.ts` covers the menu by itself. Nothing covers the row tap -> sheet -> store -> canvas path.

## P2 2: Touch drag is tested only by faking layout in jsdom

In `Draggable.test.ts`, "drops what a touch drags on the element under the pointer" mocks `document.elementFromPoint` to return a hand-made div. "keeps a touch on it from panning the canvas" checks that `stopPropagation` was called on `touchstart`. jsdom has no layout, so these only show that the code calls `elementFromPoint` and stops propagation. They do not show that a touch drag from an output reaches the input terminal and connects it, or that dragging a step moves the step without panning the canvas. The receiving side, `NodeInput.onTerminalDrop` -> `connectDropped`, has no test at any layer.

Fix: drop those cases and "drops nothing when the pointer did not move". Add a `touch_drag(source, target)` method to `HasDriverProtocol`: Selenium can use `ActionBuilder` with a `POINTER_TOUCH` `PointerInput`, and Playwright can use CDP `Input.dispatchTouchEvent`. Use it in a phone E2E test that drags output -> input and asserts the connector, and that drags a step and asserts that it moved. If one backend cannot do this, gate the test with `@selenium_only`/`@playwright_only` and a reason. If E2E touch drag is out of reach, the fallback is a `NodeInput` unit test that dispatches `terminaldrop` and asserts that the connection store gained the connection. Keep the two `pointercancel` cases, because they guard the one desktop-visible change in `useDraggable.js`.

## P2 3: No phone E2E for the workflow run form and invocation view

Step 3 of the manual testing instructions runs a workflow and opens the invocation. The gist lists the run form (only the title bar with Run stays in view) and the invocation view as changed for phones. No E2E test covers either. Add a `mobile_viewport` test that uses `RunsWorkflows` (`workflow_run_open_workflow`, `workflow_run_submit`, `workflow_run_wait_for_ok`) and calls `_assert_center_panel_fills_screen()` on the run form and on the invocation. This shows that Run can be reached and that the form submits on a phone.

## P3 1: Hard-coded selectors and missing helpers in test_phone_layout.py

The test hard-codes these selectors instead of defining them in `navigation.yml`: `'workflow step action bar'`, `'edit selected step'`, `'expand step form'`, `'deselect step'`, `'markdown insert button'`, the workflow list `'toggle search'`, `.flex-panel` and its children, `#center .history-layout`, `#center .published-item-about` and `#tool-run-outputs`. The E2E guide's best practice #9 is to define them there. `.tool-inspector` already exists as `workflow_editor.node_inspector`. The test waits on that component but passes a raw string to `COVERS_CANVAS_JS`. Two more helpers would serve later phone tests:

- A `NavigatesGalaxy` helper for opening the compact history panel. The steps are repeated twice.
- A shared phone-layout assertion mixin holding `_assert_center_panel_fills_screen()`.

## P3 2: Layout asserts that depend on transitions in test_workflow_editor

Some layout checks run with no wait or retry:

- `assert self.execute_script(COVERS_CANVAS_JS, ".tool-inspector") == [1, 1]` runs right after clicking "expand step form".
- The 0.4–0.7 ratio check runs right after `wait_for_visible`.
- The `data-active` checks run right after the field is hidden.

Wrap these in `@retry_assertion_during_transitions`. Compare the coverage ratios with a tolerance instead of exact float equality. Separately, the tests that create datasets lack `@managed_history`.

## P3 3: usePdfViewer.test.ts mocks the API and all of @vueuse/core

`vi.mock("@/api/plugins")` replaces `fetchPlugin`. The client README prefers MSW: use `useServerMock` with `http.get("/api/plugins/{id}")` returning 200 or 404, so the test runs the real request and error path. `vi.mock("@vueuse/core", () => ({ useMediaQuery }))` replaces the whole library. Stub `matchMedia` instead.

There are now three ways to fake the viewport. `Analysis.test.ts` has a private `stubViewport`, `useCollapsibleSearch.test.ts` mocks `useCompactViewport`, and this file mocks `@vueuse/core`. One shared helper under `tests/vitest/` would be the reusable abstraction.

## P3 4: Vitest cases that the phone E2E tests already cover

Two groups of Vitest cases repeat what the phone E2E tests already check:

- **`Analysis.test.ts`.**
  - "shows the history panel next to the center panel on a wide viewport" is exercised by every desktop Selenium test, and it asserts only classes and whether elements exist.
  - "starts with the panels closed on a compact viewport" repeats what `test_run_tool_and_view_dataset` and `test_workflow_editor` check.
  - The "closes it on navigation" half of the third test is covered by `test_run_tool_and_view_dataset`.

  Keep only the one-panel-at-a-time assertions, or add them to the E2E test and drop the Vitest cases.
- **`useCollapsibleSearch.test.ts`.** "closes the search and keeps its query" repeats `test_history_search_behind_toggle`. The first test sets the module-level `isCompact` to `false` and resets it at the end of its own body, so a failing assertion leaks the value into later tests. Reset it in `beforeEach`.

## P3 5: The list-page search toggle is not exercised end to end (optional)

`test_side_panel_covers_workflow_list` checks only that the list's search toggle is visible and that a side panel covers it. The list pages wire up `SearchToggle`, `ListHeader` and `useCollapsibleSearch` differently from the history panel, and no test runs that path. Open the toggle, filter the workflow list, close the toggle, and assert that the list stays filtered and the toggle is marked. A `_assert_center_panel_fills_screen()` check on `datasets/list` and on one grid page would also catch the horizontal overflow regressions that the author's crawl found.
