# Refactor attempt: round 1 P2 5 (page-scroll override and sticky list footer)

- Profile: refactor attempt
- Model: Claude Opus 5.5
- Effort: medium
- Base: `c4f3ca9ef51` (PR head `1ba3d60718f` plus our round 1 review commits)
- Commit: `3fdec48a470` "Share the phone page-scroll and sticky list footer styles", on `pr_25498_r1_p2_5_attempt` in `~/projects/worktrees/galaxy/pr/25498_attempts/p2_5` (not pushed)

## What the refactor does

It adds three mixins to `client/src/style/scss/_breakpoints.scss`, which every affected component already imports.

- `scroll-with-page` is `flex: none; height: auto; overflow: visible`, all `!important`. Its comment explains why: on a phone the page scrolls as a whole, and the `!important` beats Bootstrap's `h-100`, `flex-grow-1` and `overflow-auto`.
- `compact-sticky-list-footer($actions, $background)` holds the pinned list footer that `HistoryList.vue` and `WorkflowList.vue` each had as a 30-line copy. That covers the sticky offset `bottom: -0.25rem` over the list's `p-1` padding, the wrapping, the static bulk actions and the landscape variant.
- `short-viewport-unpinned-footer($actions)` is the landscape rule from the design doc: a footer scrolls with its list unless it holds selection actions. It is used by the footer mixin and by `GridList.vue`'s `.grid-footer`.

`ListingLayout.vue` now grows with its rows on a compact viewport by itself, which matches the `scroller()` walk to the nearest scrolling ancestor added by our P3 1 commit. `HistoryPanel.vue` and `CollectionPanel.vue` no longer override `:deep(.listing-layout)`. Every scroll-override block uses the mixin now. That is the ten components the finding names plus `CuratedWorkflowList.vue`, an eleventh copy the finding missed. `Analysis.vue` is untouched.

## Before and after

| Measure | Before | After |
|---|---|---|
| Scroll-override blocks written out by hand | 11 components (each with its own subset of the three properties, some `!important`, some not) | 0; one mixin, 12 include sites (11 components and `ListingLayout`) |
| `!important` in the style blocks of the 13 touched components | 30 | 9 (all unrelated: `GridList` 5, `WorkflowRunFormSimple` 3 for width/height, `WorkflowInvocationState` 1), plus 6 in the shared mixins |
| Parents overriding `ListingLayout` via `:deep(.listing-layout)` | 2 | 0 |
| Pinned list footer copies | 2 full (about 30 lines each) and a third version of the landscape rule in `GridList` | 1 mixin; `HistoryList` and `WorkflowList` include it in one line each; `GridList` includes the landscape rule |
| Lines (14 files) | | +95 / -131 |

Single source of truth: yes, for both concerns. A commit like `1ba3d60718f`, which made the same `bottom: -0.25rem` change in two files, would now change one line in `_breakpoints.scss`. A new phone page that needs to scroll with the page needs one `@include scroll-with-page` per box, not a hand-picked subset of three properties. Encapsulation is better for the listing: `ListingLayout` now owns both how it lays out on a phone and which element it scrolls, so the coupling behind P3 1 is gone. The mixins state the reasons (Bootstrap utilities, the padding offset, the landscape rule) once, not in each component's comment.

## What got worse or stayed

- The mixin applies all three properties everywhere, so a few boxes get declarations that were not there before (`flex: none` on boxes that are not flex items, `overflow: visible` on boxes whose overflow was already visible, `!important` where the old rule had none). I checked each target and these are no-ops (see risk), but the override is now slightly broader than strictly needed at each site.
- `_breakpoints.scss` now holds layout mixins as well as media-query mixins. The file name is a little less accurate. A separate `_compactLayout.scss` would need its own import in every component, which didn't seem worth it.
- `HistoryView.vue` still uses `:deep(.history-layout)` and `:deep(.dataset-collection-panel)` to stop the panels being their own scroller when they are shown in the center panel. Removing that needs the panels to know whether they are in the side panel or the center, which is shell and overlay territory that other agents are refactoring. I left it alone.
- `--center-scroll-padding`: the finding calls it an unstated contract, but `Analysis.vue` already comments it ("Sticky content is held back by the padding of its scroller; this tells it by how much"). I only added a pointer comment at its one consumer in `HistoryPanel.vue`. The list footers' `-0.25rem` is the same idea with a hard-coded `p-1` padding, as in `GridList`'s rule already on dev (`8ada8a8f34e`). One generic scroller-padding variable could unify the two, but it would touch `Analysis.vue` and the list roots for little gain.

## Behaviour risk

Nothing was run: no SCSS compile, no lint, no Vitest, no Selenium, no device check. The worktree is not bootstrapped. I checked that each touched `.vue` file imports `@/style/scss/_breakpoints.scss`, and that `$body-bg` is in scope where the footer mixin is included (both lists import `theme/blue.scss`).

By reading, the computed styles should be unchanged at every site.

- Boxes that newly get `flex: none` either aren't flex items or sit in a column whose height is now `auto`, so there's no free space to grow into. The two that lose a Bootstrap `flex-grow-1` on a phone are `.invocation-list-content` (short viewport only) and `.workflow-run-form-parameters`. Shrinking is already blocked because `overflow: visible` makes the minimum height the content height.
- The `ListingLayout` rule moved from the parents into the component. The specificity is still enough: it comes after the desktop rule in the same scoped block, inside the media query, with `!important` on height and overflow.

Worth a device or Selenium check:

- History panel and collection panel on a phone: sticky operations bar, new query scrolls to top (the P3 1 test), and scroll-to-HID jumps.
- History list and workflow list footers, portrait and landscape: pinned at the edge, unpinned in landscape without a selection, actions beside the pages in landscape.
- Grid list footer in landscape.
- Invocation list in landscape, and the run form's sticky title bar.

The existing `test_phone_layout.py` tests cover the history panel, the workflow list footer and the invocation list in landscape. Desktop (≥768px) is untouched: every change is inside `compact-viewport`, `short-viewport` (always nested in `compact-viewport`) or a mixin only included there.

## Recommendation

**Adopt.** It turns eleven slightly different hand-written overrides and two 30-line footer copies into three named mixins with the reasons stated once. It also removes the parent overrides of `ListingLayout` that caused P3 1, with no intended behaviour change. The finding text should drop the "unstated contract" claim about `--center-scroll-padding`, which `Analysis.vue` already comments, and should mention `CuratedWorkflowList.vue` as the eleventh copy.

Suggested "fix" text if adopted:

> Added `scroll-with-page`, `compact-sticky-list-footer($actions, $background)` and `short-viewport-unpinned-footer($actions)` next to the breakpoint mixins in `_breakpoints.scss`. The eleven components that wrote out the page-scroll override (including `CuratedWorkflowList.vue`) now include the first. `HistoryList.vue` and `WorkflowList.vue` include the footer mixin in place of their copies, and `GridList.vue` uses the landscape footer rule, so a change like `1ba3d60718f` now touches one place. `ListingLayout.vue` now grows with its rows on a phone by itself, next to its nearest-scroller lookup, so the history and collection panels no longer override `:deep(.listing-layout)`. No behaviour change is intended. The SCSS wasn't compiled and the phone tests weren't run.
