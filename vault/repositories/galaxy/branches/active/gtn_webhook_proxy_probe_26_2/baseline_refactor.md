Run via claude-fable-5-2 at high effort.

No refactoring of the base branch was performed. The branch already leads with a "Baseline tests" commit that holds all of its behavior-preserving work, and nothing in the two later commits should move ahead of the fix.

## The history as it stands

Three commits on `origin/release_26.2`, reviewed at `4faf39e52ea`:

1. `3574875de91` **Baseline tests for tutorial mode with a proxied GTN.** Adds the `tutorial_mode` component to `navigation.yml`, moves `tutorial_mode_activate()` onto it, adds `tutorial_mode_embed()` to `NavigatesGalaxy`, moves the older `lib/galaxy_test/selenium/test_tutorial_mode.py` onto both, and adds `test/integration_selenium/test_tutorial_mode.py` with the proxied test. It does not touch `script.js`, and the proxied test passes on the base webhook.
2. `d943bebd290` **Open the real GTN in tutorial mode when Galaxy doesn't proxy it.** The new probe, the unproxied test with `_answer_as_galaxy` and `_assert_public_gtn_shown`, and the admin doc.
3. `4faf39e52ea` **Fall back to the real GTN when the tutorial mode proxy check fails.** The rejection handler, the `showOverlay()` guard, and the failed-probe test with `_fail_request`.

## Why nothing changes

- **The refactoring is already ahead of the fix.** Everything in commit 1 leaves the base branch's behavior alone, so the commit can be split into its own PR as it is.
- **Not splitting commit 1 in two.** The navigation component and helpers could be a separate refactor commit ahead of the test. They are about 25 lines whose only consumers are the test in the same commit and the older test moved with them, and the "Baseline tests" commit is meant to stay first.
- **Commit 2 has no refactoring in it.** Its `script.js` change is the fix, and its test helpers are used first by the test it adds.
- **Commit 3's reshaping of the probe is not a separable refactor.** Turning the handler into one that returns a boolean, so that a rejection can return `false` too, could in principle land before the fix against the old `fetch("/training-material/")`. It would be a five-line commit in a file where the branch is keeping its diff small, and it only makes sense next to the rejection handler that needs it.
- **The `showOverlay()` guard is a behavior change.** The base webhook throws on a second click during the probe as well, so it is a fix and belongs after the baseline.
- **The stub's `api/swagger.json` answer in commit 1** is unused against the base webhook. Earlier reviews kept it so the baseline test file doesn't change in the fix commit; that still holds.

If the optional `gtnIsProxied()` extraction from the [thermo-nuclear review](thermo_nuclear_review.md) is taken, it goes in commit 2 with the fix, and commit 3 adds the rejection handler to it.
