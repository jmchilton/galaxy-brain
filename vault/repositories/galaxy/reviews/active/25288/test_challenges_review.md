# Test challenge review: #25288

Profile `gx_test_challenger`, Claude Opus 5.5, medium effort. Reviewed commit `46187b7220c2f4e33546753ebe91ff45fd7c4e65`. Read only; no tests run. Details and test plan: [test_challenges_debrief.md](test_challenges_debrief.md).

Verdict: no blockers. Move the coverage from Vitest to the existing E2E test.

## P2 1: The E2E test can pass without the fix

`test_output_urls_expand_outputs` never waits for the sibling outputs, and `assert_in_window` stops at its first success. The target is in view before the siblings push it down, so the test passes on unfixed code unless timing is unlucky. The PR's red case needed manual 8x CPU throttling.

Fix: wait for the sibling outputs to render before `assert_in_window`. Also add a Playwright-only test that holds the siblings' `/api/datasets/{id}?view=detailed` requests with `page.route` until the target has expanded, then releases them. Confirm it fails without the `GenericItem.vue` change.

## P2 2: The new Vitest specs fake browser layout

All four specs in "keeping a URL target aligned" stub `ResizeObserver`, then count `disconnect` and `scrollIntoView` calls. jsdom has no layout, so none shows that the output stays in view. They pin internals: which children are observed, the 3000 ms constant, the `stopAligning` bookkeeping. Each also runs for both `hda` and `hdca`, which this code doesn't distinguish.

Fix: drop the four specs with `stubResizeObserver`, `attachScroller` and `mountItem`'s `attachTo`, once P2 1 covers the behavior.

## P3 1: VueUse would replace the teardown code under test

`keepAligned` tracks its own observer, timer and listeners, which is why the unmount and re-expand specs exist. `useResizeObserver`, `useEventListener` and `useTimeoutFn` from `@vueuse/core`, already imported in this file, clean up by themselves.
