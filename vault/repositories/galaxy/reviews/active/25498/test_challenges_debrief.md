# Test challenges debrief: PR #25498 (phone layout)

Profile: gx_test_challenger. Model: Claude Opus 5.5, effort medium. Reviewed commit `0825f041a56af21db90d9b60e0ea11751ce6e11a`.

Review mode (REVIEW_DIRECTORY): nothing in the PR was edited; every drop, rewrite and implement below is a recommendation.

## What the branch tests

| Test | Layer | Covers |
|---|---|---|
| `client/src/composables/useCollapsibleSearch.test.ts` | Vitest, composable | search toggle state, focus, query kept on close, advanced search |
| `client/src/composables/usePdfViewer.test.ts` | Vitest, composable | touch/PDF gating, plugin lookup, fallback when plugin missing |
| `client/src/components/Workflow/Editor/composables/useRowTap.test.ts` | Vitest, composable | tap vs drag threshold, control clicks, enabled-at-press |
| `client/src/components/Workflow/Editor/Draggable.test.ts` | Vitest, `mount` | touch drop via `elementFromPoint`, no-move, `pointercancel`, native drag survives cancel, touchstart propagation |
| `client/src/components/Workflow/Editor/ConnectionMenu.test.ts` | Vitest, `mount` with real stores | labels (no "null"), connect/disconnect toggle, empty state |
| `client/src/entry/analysis/modules/Analysis.test.ts` (3 new) | Vitest, `mount` + stubbed `matchMedia` | wide vs compact shell, one panel at a time, close on navigation |
| `lib/galaxy_test/selenium/test_phone_layout.py` (6 tests) | Selenium/Playwright with phone emulation | tool run + dataset view, history search toggle, side panel over workflow list, published history, workflow editor step selection/form, page editor insert sheet |
| `lib/galaxy/selenium/driver_factory.py`, `framework.py` | framework | `mobile_viewport` class flag -> Chromium mobile emulation (Selenium local/remote, Playwright) |

Overall the shape is good: the framework addition (`mobile_viewport`) is a reusable abstraction, the E2E tests assert visible outcomes (center panel width equals layout width, `elementFromPoint` occlusion, canvas coverage ratios) rather than classes, and most Vitest files test composables with real DOM events instead of mocks. The gaps are concentrated in the headline workflow-editor touch features, which are only covered by jsdom tests that fake the browser.

## Unit test challenges

### Draggable.test.ts

- "drops what a touch drags on the element under the pointer": mocks `document.elementFromPoint` to return a hand-made div. jsdom has no layout, so this proves only that `onEnd` calls `elementFromPoint` and dispatches `terminaldrop` on whatever comes back. The real question (does a touch drag from an output terminal land on the input terminal and make a connection) is untested at any layer: the receiving side, `NodeInput.onTerminalDrop` -> `connectDropped`, has no test at all. Recommendation: drop this test and cover the behaviour E2E (see E2E gaps, touch connection). If an E2E touch drag proves too costly for both backends, the next-best unit test is on the receiver: mount `NodeInput` and dispatch a `terminaldrop` CustomEvent with `{stepId, output}` and assert a connection is added to the connection store; that tests Galaxy logic, not jsdom.
- "keeps a touch on it from panning the canvas": asserts `stopPropagation` on `touchstart` by listening on `document.body`. This is the implementation (the listener exists); the user-visible effect, that dragging a step by touch moves the step and does not pan the canvas, needs layout. Recommendation: drop and assert in E2E (step position changes, canvas transform does not).
- "drops nothing when the pointer did not move": a negative of the mocked `elementFromPoint` path; goes with the first test. Drop.
- "ends the drag when the browser cancels the pointer" and "keeps a native drag going when it cancels the pointer": keep. These test the new `pointercancel`/`nativeDrag` logic in `useDraggable.js`, which is the one desktop-visible change in the editor ("one added check when a drag is cancelled"), and the second is a real regression guard for mouse drags. Optional: these test `useDraggable` behaviour, so they could target the composable directly instead of mounting `Draggable.vue` with pinia, a fake transform and `mockOffset`; not required.

### ConnectionMenu.test.ts

Keep. Uses real stores and real `terminalFactory` with fixtures (no mocks), and pins the desktop-visible fix ("names the tool of a step without a label instead of null"). The connect/disconnect round trip checks the connection store, which is Galaxy logic. `mount(ConnectionMenu as any, ...)` loses typing; minor. The "No compatible output found" case was already behaviour on `dev`, so it is baseline coverage, fine.

### useRowTap.test.ts

Keep. A small pure composable whose tests drove its design (movement threshold, `enabled` read at press, clicks on controls ignored). Plain DOM, no mocks. The "began while disabled" case encodes a non-obvious ordering requirement that would be hard to see in an E2E failure.

### useCollapsibleSearch.test.ts

- Mostly fine: plain refs and a real input element.
- "closes the search and keeps its query" overlaps `test_history_search_behind_toggle`, which asserts exactly that (query kept, field hidden, toggle `data-active="true"`, value still "apple" on reopen). Candidate to drop as duplicated by E2E; keep the cases E2E does not reach: "stays closed when something else sets a query", "shows the search with its advanced search", "keeps the search in view where nothing shows the toggle", and focus on open (E2E types after clicking but does not assert focus).
- Test hygiene: the module-level `isCompact` ref is set to `false` and reset at the end of the first test body; a failing assertion leaks `false` into later tests. Reset it in a `beforeEach`.
- `vi.mock("@/composables/useCompactViewport")` vs `Analysis.test.ts`, which stubs `matchMedia` with `COMPACT_VIEWPORT_QUERY`. Two different ways to fake the same viewport in one PR. A shared test helper (e.g. `stubCompactViewport(compact)` under `tests/vitest/`) used by both would be the reusable abstraction; today `stubViewport` lives private inside `Analysis.test.ts`.

### usePdfViewer.test.ts

- Mocks all of `@vueuse/core` with `{ useMediaQuery }` and `@/api/plugins` with `vi.fn()`. The client README says MSW (`useServerMock`) is the preferred way to mock API calls. Rewrite the plugin lookup with `server.use(http.get("/api/plugins/{id}", ...))` returning 200 or 404, so the test covers the real `fetchPlugin` request and error path rather than a stubbed function. Replace the whole-module `@vueuse/core` mock with a `matchMedia` stub (same helper as above), which also stops the mock from silently hiding any other `@vueuse/core` import the composable picks up later.
- The five cases are behaviour, not implementation; keep them after the rewrite.

### Analysis.test.ts (three new tests)

- "shows the history panel next to the center panel on a wide viewport": every existing desktop Selenium test exercises this; it also asserts classes (`compact-shell`) and DOM presence only. Drop.
- "starts with the panels closed on a compact viewport": duplicated by `test_run_tool_and_view_dataset` / `test_workflow_editor` (history panel absent, center panel fills screen). Drop or fold into the next one.
- "opens one panel at a time on a compact viewport and closes it on navigation": the "closes on navigation" half is covered by `test_run_tool_and_view_dataset` (history panel gone after `display_dataset`). The "one at a time" half (opening history closes tools; opening tools closes history) is not asserted in E2E. Either keep only the one-at-a-time assertions here, or add them to the E2E (after `history_panel.compact_toggle` click, assert `toolbox_panel` absent, and vice versa) and drop the Vitest.

## API/integration tests

None added; none needed: the PR has no server changes beyond the Selenium driver factory.

## E2E/Selenium challenges

### Gaps

1. **Touch connections and the connection sheet in the workflow editor (highest value).** The PR's headline editor features are "steps move and connections are drawn by touch" and "a tap on an input or output of the selected step opens its possible connections as a sheet". `test_workflow_editor` covers selection, the action bar, the form and expand/close, but never connects anything, never moves a step, and never uses Duplicate or Delete.
   - Sheet path (cheap, click-only, both backends): upload a workflow with `input1` and an unconnected `cat1` (or reuse `EDITOR_WORKFLOW` and disconnect via the sheet), tap the cat1 step title, tap its `input1` row, wait for the ConnectionMenu sheet, click "Connect to output of step 1: ...", assert `editor.connector_for(sink_id=..., source_id=...)` is visible (helpers `workflow_editor_source_sink_terminal_ids` already exist), save and check via `workflow_populator.download_workflow` that the connection persisted. Repeat with "Disconnect from".
   - Action bar: click "duplicate selected step" and assert a second `cat1` node exists; click "delete selected step" and assert the node is gone.
   - Touch drag (more work): Selenium supports touch pointers (`ActionBuilder` with `PointerInput(interaction.POINTER_TOUCH, ...)`); Playwright needs CDP `Input.dispatchTouchEvent` or `page.touchscreen` plus manual moves. A `touch_drag(source, target)` method on `HasDriverProtocol` with both implementations would let the test drag output -> input and assert the connector, and drag a step and assert its position changed while the canvas transform did not. This replaces the dropped `Draggable.test.ts` cases. If one backend can't do it, gate with `@selenium_only("...")`/`@playwright_only("...")` with a reason.
2. **Workflow run form on a phone.** Manual-test steps 3 in the PR description run a workflow and open the invocation; the gist lists the run form (title bar with Run stays in view) and invocation view as changed. No phone E2E. Add a test using `RunsWorkflows` (`workflow_run_open_workflow`, `workflow_run_submit`, `workflow_run_wait_for_ok`) under `mobile_viewport`, plus `_assert_center_panel_fills_screen()` on the run form and the invocation view. Most value: proves Run is reachable and the form submits on a phone.
3. **List search toggle on a list page.** `test_side_panel_covers_workflow_list` only checks the toggle is visible and is covered by a side panel. The list-page path of `useCollapsibleSearch` + `SearchToggle` + `ListHeader` (different wiring from the history panel) is not exercised: open the toggle, type a query that filters the list, close, assert the list stays filtered and the toggle is marked.
4. **Grid lists as cards / stacked tables.** Not E2E-tested (invocations grid, datasets list, library folder). A light check with `_assert_center_panel_fills_screen()` on `datasets/list` and a grid page would catch horizontal overflow regressions, which is the kind of breakage the author's crawl caught. Optional.
5. **Short viewport (phone on its side).** The framework has one fixed metric set; landscape cannot be tested. Optional: make the class attribute accept a size (e.g. `mobile_viewport = "landscape"`) so a later test can cover the rail. Not needed for this PR.
6. **PDF viewer on touch.** Emulation sets `touch: True`, so `(hover: none) and (pointer: coarse)` should match; an E2E viewing a PDF dataset would replace the mocked `usePdfViewer` unit test, if the `pdf` visualization plugin is available in the test server. Unverified; optional.

### Test-code quality in test_phone_layout.py

- Raw selectors in test code instead of `navigation.yml`: `[data-description='workflow step action bar']`, `'edit selected step'`, `'expand step form'`, `'deselect step'`, `'markdown insert button'`, `'toggle search'` on the workflow list, `.flex-panel`, `.flex-panel .toolMenuContainer`, `.flex-panel .activity-panel-heading`, `#center .history-layout`, `#center .published-item-about`, `.workflow-editor .flex-panel`, `#tool-run-outputs`. Best practice #9 in the E2E guide: define them in `navigation.yml` (e.g. under `workflow_editor`: `step_action_bar`, `edit_selected_step`, `duplicate_selected_step`, `delete_selected_step`, `deselect_step`, `expand_step_form`; under `pages.editor`: `insert_button`). `#workflow-save-button` and `.tool-inspector` already exist as `workflow_editor.save_button` / `node_inspector`, and the test uses the component for `node_inspector` waits but a raw string for the JS ratio check; pass the component's selector instead.
- Repeated UI operations belong in `NavigatesGalaxy`: "open the history panel on a phone" (`history_panel.compact_toggle.wait_for_and_click()` + wait) appears twice; a `history_panel_open_compact()` helper would serve future phone tests. `_assert_center_panel_fills_screen()` is a reusable assertion; a `UsesPhoneLayoutAssertions` mixin (or a method on the framework) makes it available to other `mobile_viewport` classes.
- Transition-sensitive asserts without retry: `assert self.execute_script(COVERS_CANVAS_JS, ".tool-inspector") == [1, 1]` runs immediately after clicking "expand step form"; the 0.4-0.7 ratio check runs right after `node_inspector.wait_for_visible()`; the `data-active` attribute checks follow a hide. Wrap these in `@retry_assertion_during_transitions` helpers. Exact float equality `covered_width == 1` / `== [1, 1]` is also fragile against subpixel layout; compare with a tolerance.
- Tests that create datasets (`test_run_tool_and_view_dataset`, `test_history_search_behind_toggle`, `test_published_history`) lack `@managed_history`.

## Infrastructure

`mobile_viewport` on the test class -> `get_configured_driver(mobile=...)` -> Chromium mobile emulation is a clean, reusable addition, and `NotImplementedError` for non-Chromium is the right rejection. No dedicated test needed: `test_phone_layout.py` asserts `clientWidth == MOBILE_WINDOW_WIDTH`, which proves emulation (and the viewport meta tag) took effect.

## Test plan summary

| Priority | Action |
|---|---|
| P2 | Add phone E2E for the connection sheet (connect + disconnect, persisted on save) and the action bar Duplicate/Delete |
| P2 | Drop the `elementFromPoint`-mocked and `touchstart`-propagation cases of `Draggable.test.ts`; cover touch drag of a connection and of a step in E2E via a `touch_drag` driver helper (or, failing that, a `NodeInput` `terminaldrop` -> connection unit test) |
| P2 | Add a phone E2E that runs a workflow from the run form and opens the invocation |
| P3 | Move hard-coded selectors in `test_phone_layout.py` to `navigation.yml`; add `NavigatesGalaxy` helper for opening the compact history panel |
| P3 | Retry/tolerance for transition-sensitive layout asserts in `test_workflow_editor`; `@managed_history` |
| P3 | `usePdfViewer.test.ts`: MSW for `/api/plugins/{id}` instead of `vi.mock("@/api/plugins")`; `matchMedia` stub instead of mocking all of `@vueuse/core`; share one viewport stub helper with `Analysis.test.ts` and `useCollapsibleSearch.test.ts` |
| P3 | Drop Analysis.test.ts cases duplicated by E2E; keep or move "one panel at a time" into E2E |
| P3 | `useCollapsibleSearch.test.ts`: drop the case duplicated by E2E; reset `isCompact` in `beforeEach` |
| P3 (optional) | E2E for list-page search toggle; overflow check on datasets list and a grid |
