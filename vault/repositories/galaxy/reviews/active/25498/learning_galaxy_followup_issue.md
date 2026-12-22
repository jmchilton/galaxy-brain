# Learning Galaxy follow-up - PR #25498

Reviewed commit: `0825f041a56af21db90d9b60e0ea11751ce6e11a`

## Stale research (conflicts with the pre-PR baseline)

None. `Component - Workflow Editor Terminals`, `Component - E2E Tests - Writing` and `Component - Galaxy UI Buttons and Tooltips` all describe `dev` accurately for the parts this PR touches.

## Post-merge activities

If the PR merges, update these notes:

- **`vault/research/Component - Workflow Editor Terminals.md`**
  - `NodeInput.vue` section: connections now arrive through two paths, the native `drop` (with `dataTransfer` JSON) and the synthetic bubbling `terminaldrop` CustomEvent (`modules/terminalDrop.ts`, `TERMINAL_DROP_EVENT` / `TerminalDropData`), which `Draggable.onEnd` dispatches on the element under the pointer after a touch or pen drag. Both go through `connectDropped()`.
  - `NodeInput.vue` / `NodeOutput.vue`: add the compact-viewport "connect by tap" rows (`connectByTap` prop from `Node.vue`, `composables/useRowTap.ts`). `NodeInput` now hosts a `ConnectionMenu` too.
  - `ConnectionMenu.vue` section: it no longer takes only `OutputTerminals` and is no longer keyboard-only. It accepts `OutputTerminals | InputTerminals`. For an input it lists the compatible outputs across all steps, using `effectiveOutputExtensions` (new `modules/outputExtensions.ts`, extracted from `NodeOutput`) and existing connections. Choices carry their own `toggle` closure. On a compact viewport it teleports to `body` as a bottom sheet. Its empty-state text and its labels changed ("No compatible output found", step name used when the step has no label).
  - Key-file table: add `modules/terminalDrop.ts`, `modules/outputExtensions.ts`, `composables/useRowTap.ts`.
- **`vault/research/Component - E2E Tests - Writing.md`**
  - Driver section: `ConfiguredDriver(mobile=True)` and the `mobile_viewport = True` class attribute on `TestWithSeleniumMixin` run a test class in an emulated phone (Pixel 7 metrics, touch, viewport meta honoured). This uses Chrome `mobileEmulation` for Selenium local and remote, and `is_mobile`/`has_touch` pages for Playwright. Other browsers raise `NotImplementedError`. Point to `lib/galaxy_test/selenium/test_phone_layout.py` as the example, including its JS layout probes.
- **`vault/research/Component - Galaxy UI Buttons and Tooltips.md`**
  - Briefly mention that GButton and GLink now take the `touch-target` / `touch-target-inline` mixins (`client/packages/ui/src/styles/_touch-target.scss`), which enforce a 24 px minimum on compact viewports. Note that the UI package repeats the 767.98px breakpoint literal.
- **Queued research** (see `learning_galaxy.md`): when `gx_research` processes `client_application_shell_and_activity_bar.md` and the extended `workflow_graph_canvas_and_layout.md`, describe the compact-shell and touch behaviour as merged rather than proposed.
