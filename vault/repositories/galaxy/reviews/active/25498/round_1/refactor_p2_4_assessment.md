# Refactor attempt: round 1 P2 4 (compactShell.scss styles ActivityBar and FlexPanel internals)

- Profile: refactor attempt
- Model: Claude Opus 5.5, effort medium
- Base: `c4f3ca9ef51` (PR head `1ba3d60718f` plus round 1 review commits)
- Commit: `146ecb0d12c` on `pr_25498_r1_p2_4_attempt` (worktree `~/projects/worktrees/galaxy/pr/25498_attempts/p2_4`, not pushed)

## What the refactor does

The phone presentation now belongs to the components that own the markup. `ActivityBar` gets a `compact` prop: a bottom bar that scrolls sideways, or on a short viewport a rail that scrolls up and down. It drops the header and separator, turns off tooltips through its existing `activity-popper-disabled` class, and opens its side panel as an overlay. It also gets a `pinned` slot for items that stay in view at the end of the bar (`position: sticky`). The History toggle moves into that slot, so nothing is positioned absolutely over the bar any more. `FlexPanel` gets an `overlay` prop. The panel then covers its positioned container less `--flex-panel-overlay-inset`, shows no drag handle, collapse button or border line, and renders nothing while closed. The four shells (`Analysis.vue`, the workflow editor `Index.vue`, `PublishedItem.vue`, `WorkflowPublished.vue`) pass `:compact="isCompact"`. `Analysis.vue` and `TextEditor.vue` pass `:overlay="isCompact"` to their panels. `compactShell.scss` keeps only the shell's own layout: `column-reverse` on a tall viewport, `#center`, and the overlay inset value. The bar's dimensions are now two shared SCSS variables in `_breakpoints.scss` rather than runtime custom properties. The PR's added `activity-bar-header` class goes back to dev's markup, since nothing uses it now.

## Before and after

| Measure | Before (`c4f3ca9ef51`) | After (`146ecb0d12c`) |
|---|---|---|
| `compactShell.scss` lines | 123 | 27 |
| `!important` for the shell's presentation | 5 in `compactShell.scss` | 0 |
| Global selectors on another component's private classes | 13 (`.activity-bar-container`, `.activity-bar`, `.activity-bar-header`, `.activity-bar-separator`, `.popper-element`, `.nav`, `.activity-item`, `.nav-title`, `.flex-panel`, `::after`, `.drag-handle`, `.collapse-button`, `.flex-panel-closed`) | 0. The shell styles only its own `#center` and sets FlexPanel's documented custom property |
| `:deep` into another component for this layout | 3 (`Analysis.vue` `.activity-bar-container`; `TextEditor.vue` `.flex-panel.left`, `.flex-panel-closed`) | 0 |
| Copies of the overlay rules | 2 (shell, `TextEditor.vue`, about 20 lines each) | 1, in `FlexPanel.vue` (12 lines) |
| History button | `position: absolute` with z-index 101 over the bar, plus padding pushed into the bar with `:deep` | ordinary content of `ActivityBar`'s `pinned` slot |
| New API | none | `ActivityBar.compact`, `ActivityBar` slot `pinned`, `FlexPanel.overlay`, CSS custom property `--flex-panel-overlay-inset`, SCSS `$compact-activity-bar-height` and `$compact-activity-width` |

Total diff: 11 files, +216/−200.

Encapsulation: the case that broke in a2b051aaa72, where the activity bar's list markup changed under the phone shell, can't happen silently any more. The compact styles sit in the same file as the template they style. The compact list also gets its classes from a computed (`listClass`) instead of having the desktop classes `flex-column`, `h-100` and `p-1` overridden with `!important`. Some coupling remains: `ActivityBar`'s non-scoped style still sizes `.activity-item` and `.nav-title`, which belong to `ActivityItem`. That follows the bar's existing `.activity-can-drag .activity-item` rule and stays within `components/ActivityBar/`, so a change to `ActivityItem` is reviewed next to it. Moving that sizing into `ActivityItem` would mean drilling `compact` through `UploadItem`, `NotificationItem` and `InteractiveItem`, or adding a provide/inject. I didn't think that was worth it.

## What got worse or more complex

- `ActivityBar` gains a layout mode: its template now has `compact` branches for the header, separator, `BNav` `vertical`/`p-1`, list classes and popper class, plus about 80 lines of compact SCSS. That is where the complexity belongs, but `ActivityBar.vue` is longer (553 to about 640 lines).
- The overlay inset is an inherited custom property, so an overlay nested inside a shell inherits the shell's inset. `TextEditor` has to reset it (`--flex-panel-overlay-inset: 0`). That one declaration of intent replaces 20 copied lines, but every future nested overlay will need the same reset. A non-inheriting `@property` would avoid it, but the browser support didn't seem worth relying on.
- The `pinned` slot is generic. On a desktop it would render at the foot of the bar, but only the compact shell uses it today.
- `Analysis.test.ts` has to render the slot in its `ActivityBar` mock (12 lines instead of 1).

## Behaviour risk

Nothing was run. There is no bootstrap, so no Vitest, lint, type-check, Selenium or screenshots. These need a device or E2E check:

- **Pinned History toggle.** It used to be absolutely positioned outside the scrolling bar. Now it is sticky inside the scroller: at the right end of the bottom bar (`margin-left: auto`) and the bottom of the rail (`margin-top: auto`), with activities scrolling under it rather than stopping short of it. Check that it stays in view in both orientations with many activities, that it fills the bar's height (there is 1px less, because the bar's border now encloses it), and that its active and focus styles still look right.
- **Bottom bar and rail spacing.** The `.nav` padding is now set in CSS rather than by `p-1` classes, as is the list direction (no `flex-column`). Check item spacing and that there is no stray scrollbar, especially in the rail, where the History button is now `flex: 1` instead of a fixed 4.5rem.
- **Markdown toolbox overlay z-index.** It is now 100, FlexPanel's own, instead of 10. Check that header dropdowns of the page and report editors still open over it.
- **Overlay panels in every shell.** History, docked chat and the activity side panel in Analysis, the editor side panel, and the Markdown toolbox in the pages editor and the workflow report (which sits outside `#center`). Check their insets in tall and short orientation, and that nothing of a closed panel remains.
- **Desktop (≥768px).** It should be unchanged: no prop is passed, and the only markup difference is the reverted `activity-bar-header` class, which nothing styles. A spot check is still worthwhile.

E2E selectors keep matching: `.flex-panel` (`pages.editor.toolbox*`, `workflow_editor.side_panel`, `.flex-panel.left/right .drag-handle` on a desktop) and `[data-description="compact history toggle"]` are unchanged. `Analysis.test.ts` should keep passing with the updated mock. `TextEditor.test.ts` mocks FlexPanel and ignores the new prop.

## Recommendation: adopt

The attempt does what the finding asked, and the structure is clearly better. The global stylesheet no longer depends on two components' private markup. The duplicated overlay goes away. The History button becomes real content of the bar. The remaining coupling is inside the ActivityBar component family. It changes the API of two shared components, but only additively: every new prop defaults to today's desktop behaviour. Offer it on the review branch, flagged as needing a phone or screenshot pass before merge.

Fix text, if adopted:

> `ActivityBar` now has a `compact` prop: a bottom bar, or a rail on a short viewport, with no header or tooltips and its side panel as an overlay. It also has a `pinned` slot for items that stay in view at the end of the bar, which now holds the History toggle in place of the absolutely positioned button. `FlexPanel` has an `overlay` prop: it covers its positioned container less `--flex-panel-overlay-inset`, without drag handle or collapse button, and renders nothing while closed. The shells and `TextEditor` pass these props, so the copied overlay rules and the `:deep` overrides are gone, and `compactShell.scss` keeps only the shell's own layout and the overlay inset (123 lines down to 27, no `!important`). Nothing was run; the pinned toggle and the bar spacing need a check on a phone.
