# Test challenges: #25288

Profile `gx_test_challenger`, Claude Opus 5.5, medium effort. Reviewed commit `46187b7220c2f4e33546753ebe91ff45fd7c4e65`. Read only; no tests run.

## Unit tests (`GenericItem.test.ts`)

The PR adds four specs, each run for `hda` and `hdca` (8 runs). `keepAligned` doesn't branch on the source.

| Spec | Challenge | Recommendation |
| --- | --- | --- |
| re-aligns on list resizes until the user scrolls | Fakes layout: stubs `ResizeObserver`, fires its callback by hand, counts `scrollIntoView` calls, and asserts which DOM children are observed. Passes even if a real sibling load never resizes those children. | Drop; cover in E2E |
| stops after three seconds | Pins the constant and the `disconnect` call | Drop |
| stops when the item unmounts | Tests hand-written cleanup that VueUse does | Drop |
| stops the previous alignment when expanded again | Tests the private `stopAligning` variable through `disconnect` counts | Drop |

Dropping them removes `stubResizeObserver`, `attachScroller`, `scroller` and `mountItem`'s `attachTo`. The change of `mountItem` to `props`/`global` can stay.

Existing `scrollIntoView` specs in this file predate the PR; leave them.

## Design

Three of the four specs exist because `keepAligned` hand-rolls teardown. `useResizeObserver`, `useEventListener` and `useTimeoutFn` from `@vueuse/core` (the first already used in `GCard.vue`, `RuleGrid.vue`, `VegaWrapper.vue`) clean up on unmount, and restart when their target ref changes.

## E2E (`test_output_urls_expand_outputs`)

Existing coverage is at the right layer, but doesn't reliably cover this fix:

- `assert_in_window` retries until it first passes. The target is in view before the siblings push it down, so a check in that window passes on unfixed code. Only CI timing makes it fail.
- Nothing waits for the sibling outputs to load.
- The PR's red case needed manual 8x CPU throttling, which the committed test doesn't do.

### Test plan

1. In `test_output_urls_expand_outputs`, after opening the `outputs` URL, wait for all 12 outputs to render before `assert_in_window`. Add a `navigation.yml` selector, e.g. `workflow_output_items: '[data-description="terminal invocation output"] .content-item'`, and use `wait_for_element_count_of_at_least(12)`. Works on both backends. Siblings load only once they intersect the viewport, so check all 12 do; otherwise wait for `cat_output_00`.
2. Add a `@playwright_only("Holds sibling output requests")` test that makes the order deterministic: `self.page.route` on `**/api/datasets/*?view=detailed*`, letting the target's id through and keeping the other routes in a list. Open the URL, wait for the target's details, `continue_()` the held routes, wait for the siblings, then `assert_in_window`. Unroute at the end. Share the workflow setup through a helper.
   - Confirm it's red without the `GenericItem.vue` change. Browser scroll anchoring may hide the push once the list is scrolled; if so, adjust the output count so the list first fits in the 1000 px window.
   - Release within the 3 second cap.
3. Optional: in the same test, release half the siblings, `page.mouse.wheel` up, release the rest, and check the list wasn't pulled back.
