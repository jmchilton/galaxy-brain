# Learning Galaxy - PR #25498 "Add a phone layout to the Galaxy UI"

- Profile: `learning_galaxy` (`gx_reviews/reviewers/learning_galaxy.md`)
- Model: Claude Opus 5.5, effort medium
- Reviewed commit: `0825f041a56af21db90d9b60e0ea11751ce6e11a`

Architecturally interesting: yes. The PR adds a cross-cutting responsive layer to the client. It has one breakpoint contract shared by SCSS and TypeScript, a "compact shell" pattern reused by three shells, a collapsible search pattern, a touch-target mixin in the UI package, and a non-native drag/drop protocol in the workflow editor. It also extends the Selenium/Playwright driver factory with phone emulation. Most of the 99 files apply these pieces one component at a time.

## 1. Before the PR

### The application shell

The analysis UI is a three-column flex row. Each column is its own component, and the open side panel is persisted per user.

```mermaid
flowchart LR
    subgraph columns["#columns (Analysis.vue, d-flex row)"]
        AB["ActivityBar<br/>(vertical, left)"] --> SP["side panel<br/>(tools, workflows, ...)"]
        C["#center<br/>CenterFrame / router-view"]
        HP["FlexPanel side=right<br/>HistoryPanel"]
    end
    AS[("useActivityStore(scope)<br/>toggledSideBar in user localStorage")] -.drives.-> SP
```

- `useActivityStore` is a **scoped Pinia store** (`defineScopedStore`). Each activity bar has its own instance: `"default"` for analysis, `"workflow-editor"` for the editor. The open side bar (`toggledSideBar`) and the panel width are stored in `useUserLocalStorage`, keyed per user, so the store only gets its real value once the user is known.
- `FlexPanel` is the resizable, collapsible side column. It always started open (`show = ref(true)`).
- Three layouts use the same `#columns` / `ActivityBar` / `FlexPanel` shape: `Analysis.vue`, the workflow editor `Index.vue`, and `PublishedItem.vue`.
- The page had **no viewport meta tag** in `templates/js-app.mako`. A phone therefore laid the page out at about 980 px and scaled it down. That is why nothing responsive was ever visible on a phone, even where Bootstrap classes would have helped.
- Breakpoints existed only as Bootstrap's SCSS variables (`_breakpoints.scss`). No TypeScript code knew about them.

### Workflow editor interaction

- Steps and output terminals move through `useDraggable` (pointer events plus native `dragstart`/`dragend`). Panning and zooming the canvas use d3-zoom, which also listens to touch events.
- Connections are made by **native HTML5 drag and drop**. `NodeOutput` starts a drag whose `dataTransfer` carries `{stepId, output}` as JSON. `NodeInput.onDrop` parses it, rebuilds an output terminal with `terminalFactory`, and calls `connect()`.
- `ConnectionMenu` was keyboard-only and output-only. Pressing space on an output terminal listed `validInputTerminals()` and `getConnectedTerminals()`.
- A click on a step set `stateStore.activeNodeId`, which immediately rendered `NodeInspector`, the step form, beside the canvas.

### E2E driver

`ConfiguredDriver` built one desktop-sized browser (1280×1000) for either backend. The size was fixed, and there was no way for a test class to ask for different device characteristics.

## 2. What the PR changes

### One breakpoint, two languages

```mermaid
flowchart TB
    BP["$breakpoint-md: 768px<br/>style/scss/_breakpoints.scss"]
    BP --> MX["@mixin compact-viewport<br/>(max-width: 767.98px)"]
    BP --> SV["@mixin short-viewport / tall-viewport<br/>(landscape, height < 480px)"]
    BP -. "kept in sync by comment" .-> Q["COMPACT_VIEWPORT_QUERY<br/>useCompactViewport.ts"]
    BP -. "duplicated literal" .-> TT["$compact-viewport-max<br/>packages/ui/_touch-target.scss"]
    Q --> UCV["useCompactViewport() -> isCompact"]
    UCV --> UCS["useCompactShell()"]
    UCV --> UCSe["useCollapsibleSearch()"]
    UCV --> WE["Node / NodeInspector / ConnectionMenu"]
```

The "compact" state is defined once and read in two ways. CSS gets it through mixins, and components get it through `useCompactViewport` (a `useMediaQuery` wrapper). The UI package can't import client SCSS, so it repeats the literal. Comments keep the three copies tied together; nothing enforces it.

A second axis, **short viewport** (a phone held on its side), changes *where* the activity bar goes. It doesn't decide *whether* the layout is compact.

### The compact shell

```mermaid
flowchart TB
    subgraph shell["#columns.compact-shell (column-reverse when tall)"]
        C2["#center (full width, isolation: isolate)"]
        OV["FlexPanel / side panel<br/>position:absolute over #center"]
        AB2["ActivityBar<br/>bottom bar (tall) or left rail (short)"]
        HT["compact-history-toggle<br/>(Analysis only)"]
    end
    UCS2["useCompactShell(closePanels, activityBarId)"] -->|"isCompact -> class"| shell
    UCS2 -->|"on route change or user load:<br/>closeSideBar() + closePanels()"| OV
```

- **Behaviour and style are split on purpose.** `useCompactShell` holds the behaviour: panels start closed, and they close again whenever the route changes, so a tap in the tool panel that opens a tool form shows that form. All layout lives in the global `compactShell.scss`, keyed on `#columns.compact-shell` and `.workflow-editor.compact-shell`. A shell opts in by calling the composable and binding the class.
- The panels stay in place in the DOM. CSS repositions them over `#center` (`position: absolute` with insets taken from CSS custom properties `--compact-shell-inset-*`). Panel components therefore need no changes.
- There is one rule: one overlay at a time. In `Analysis.vue`, opening the activity side bar closes the history panel, and the new pinned History button closes the side bar. In the editor, opening the side bar deselects the active step, which closes the step form.
- `FlexPanel` gets an `initiallyShown` prop so the history panel can start closed.
- `PublishedItem.vue` takes the other route. On compact it renders the "about" content inline after the item instead of in a `FlexPanel`.

### Collapsible search

`useCollapsibleSearch(filterText, element, {showAdvanced, enabled})` and `SearchToggle.vue` hide a list's search field behind a magnifier button on compact viewports. Hiding the field keeps the query, and the toggle shows a dot while a filter is active. Its users are HistoryPanel, HistoryList, WorkflowList, DatasetList, GridList and the editor's WorkflowPanel. `.collapsible-search-group` / `.collapsible-search-field` use `order` so the field opens *below* the toggle row, leaving the toggle where the finger was.

### Touch targets

`@mixin touch-target` and `touch-target-inline` in `client/packages/ui/src/styles/_touch-target.scss` enforce WCAG 2.2 2.5.8 (24 px) inside the base components (GButton, GLink, GBadge, GCheckbox, GRadio, GDropdown). The global `compactTouch.scss` covers non-base `.btn`, `.page-link` and badges. Separately, `(hover: none) and (pointer: coarse)` sets fields to 16 px so iOS doesn't zoom in on focus. Note that this keys on the **input device**, not the viewport width, so it also applies to desktop touch screens.

### Workflow editor on touch

```mermaid
sequenceDiagram
    participant U as Finger
    participant N as Node (selected)
    participant O as NodeOutput / Draggable
    participant I as NodeInput
    participant M as ConnectionMenu (sheet)
    U->>N: tap step
    N-->>U: select only (StepActionBar: Edit / Duplicate / Delete)
    alt drag a terminal
        U->>O: pointerdown ... pointerup (no native drop)
        O->>I: elementFromPoint().dispatchEvent("terminaldrop", {stepId, output})
        I->>I: connectDropped(detail) - same path as onDrop
    else tap a row of the selected step
        U->>I: pointerdown + click (useRowTap)
        I->>M: open, listing outputs it can take
    end
```

- **Select, then act.** On compact, a tap only selects a step (`activeNodeId`). `StepActionBar` offers Edit, Duplicate and Delete, and `NodeInspector` opens only after Edit (`stepFormOpen`). The inspector becomes a half sheet whose size comes from `STEP_FORM_SHEET`. `revealBesideStepForm` pans the canvas so the edited step stays in the uncovered part. A newly inserted step is no longer auto-activated on compact.
- **A synthetic drop event.** A pointer drag by touch or pen produces no HTML5 `drop`. `Draggable.onEnd` therefore dispatches a bubbling `CustomEvent("terminaldrop")` on the element under the pointer, carrying the same payload a native drag would put in `dataTransfer`. `NodeInput` sends both `drop` and `terminaldrop` to one `connectDropped()`. This is a small new protocol between editor components (`modules/terminalDrop.ts`).
- **ConnectionMenu becomes two-directional.** It now takes `OutputTerminals | InputTerminals`. For an input it lists the outputs across the workflow it could take (using `effectiveOutputExtensions`, extracted from `NodeOutput`). On compact it is teleported to `body` as a bottom sheet. Each choice now carries its own `toggle` closure, replacing a shared object-to-terminal round trip.
- **Touch versus pan.** `Draggable` stops `touchstart` propagation so d3-zoom doesn't pan the canvas while a step moves, and sets `touch-action: none`. `useDraggable` now handles `pointercancel` but ignores it during a native drag, because a native drag itself cancels the pointer.

### E2E phone emulation

```mermaid
flowchart LR
    T["TestPhoneLayout<br/>mobile_viewport = True"] --> F["framework.get_configured_driver(mobile=...)"]
    F --> CD["ConfiguredDriver(mobile=True)"]
    CD -->|selenium local/remote| CH["Chrome mobileEmulation<br/>deviceMetrics 412x839, touch"]
    CD -->|playwright| PW["new_page(is_mobile, has_touch,<br/>device_scale_factor)"]
    CD -->|firefox etc.| X["NotImplementedError"]
```

A test class sets `mobile_viewport = True` to run in an emulated Pixel 7. A narrow desktop window isn't enough here, because emulation also honours the viewport meta tag and reports a touch screen. Only Chromium-based browsers support it. `test_phone_layout.py` measures layout with injected JS, for example how much of the canvas an element covers and whether `elementFromPoint` hits it.

## 3. Interesting code choices

- **`useCompactShell` closes panels again once the user is known.** It watches `hashedUserId` as well as `isCompact`, because `useUserLocalStorage` loads the user's last open side bar only after login state resolves. Closing once on mount would be undone by that load. This is a general trap with user-scoped local storage.
- **Tap versus drag versus click.** `useRowTap` records the position on `pointerdown` and decides on `click`, using a movement threshold of `|dx|+|dy| ≤ 9` and `composedPartialPath` + `isClickable`, so it ignores taps on inner controls. `NodeOutput` opens its menu on `click`, not `pointerup`. The compatibility mouse events a browser sends after a touch would otherwise steal focus, and the menu closes on focus loss. (`NodeOutput` writes out its own copy of the same threshold logic for the terminal tap. This is noted here for the record, not as a finding.)
- **`enabled` is read at `pointerdown`.** The tap that selects a step can't also count as a tap on that step's row.
- **`[class~="btn"]` instead of `.btn`.** Several elements `@extend .btn`. An attribute selector matches only elements that really carry the class, and avoids giving 24 px to invisible hover-only buttons.
- **`isolation: isolate` on `#center`.** This keeps the overlay panels from being covered by anything inside the centre panel, whatever its z-index, without changing every z-index in the tree.
- **`font-size: max(16px, 1em)`.** It works around iOS focus zoom without shrinking fields that were already larger. Code editors (Monaco `.inputarea`, Ace) are excluded because they size their own hidden textareas.
- **PDF datasets on touch devices** (`usePdfViewer`). It probes the `pdf` visualization plugin once with `fetchPlugin`, falls back to the browser frame if the plugin isn't installed, and exposes a `pending` state so the frame doesn't flash first.
- **`effectiveOutputExtensions`** extracts a computed from `NodeOutput` into a pure module, because the input-side ConnectionMenu needs the same "datatype after ChangeDatatypeAction" logic. This is a small reusable piece taken out of a component.

## Research requests queued

- `vault/agents/gx_research/todo/client_application_shell_and_activity_bar.md` (new)
- `vault/agents/gx_research/todo/workflow_graph_canvas_and_layout.md` (added a `Requested by` line for touch pan and drag interplay)
