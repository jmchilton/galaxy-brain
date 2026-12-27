Run via claude-fable-5-2 at high effort.

**Keep scope as implemented.** The three commits fix the 26.2 regression, cover both outcomes of the proxy check in CI, close the one other way the check could leave tutorial mode dead, and bring the admin doc in line. Every further item raised in review is either test-only convenience with no reliability gain, a fix for a problem nobody has shown to exist, or work on parts of `script.js` this regression fix doesn't otherwise touch. None of them is a related bug in the touched code, so there is nothing here for the usual lean toward expansion to pick up.

This is a second evaluation, after the expansion recommended by the [first](earlier_drafts/1/scope_evaluation.md) was approved and implemented. The scopes it rejected (URL-prefix handling in the script, having Galaxy 404 unknown paths, a `HEAD` probe) still stand as rejected. One of them changed in a helpful direction: the probe now fetches the 20 KB `api/swagger.json`, not the 86 KB `api/topics.json`, which weakens the case for `HEAD` further.

## Possible Decompositions

The branch is 177 added and 13 removed lines over six files, in three commits that each stand alone. Ways it could land:

1. **One PR, three commits** (as it stands). Baseline tests, then the fix with its test and doc, then the fallback with its test.
2. **Two PRs, tests first.**
   - PR A: the "Baseline tests" commit. It adds `test/integration_selenium/test_tutorial_mode.py` with the proxied test, the `tutorial_mode` component in `navigation.yml`, and the `tutorial_mode_activate` / `tutorial_mode_embed` helpers, and moves the older Selenium-suite test onto them. It changes no shipped behaviour and passes on `release_26.2` today.
   - PR B: the fix and the fallback, with the unproxied and failed-probe tests and the doc. It depends on PR A for the test file and helpers.
3. **Two PRs, regression first.**
   - PR A: baseline tests plus the fix (commits 1 and 2). This is everything needed to close the regression with CI coverage.
   - PR B: the fallback commit. It is hardening for a rare case, not part of the regression, and could be reviewed without urgency. It depends on PR A.
4. **Three PRs**, one per commit, in commit order. Each later one depends on the one before for the test file.

In every option the baseline commit has to land first or together with the rest: the two later tests live in the file it creates and use the component and helpers it adds.

## 1. As implemented (recommended)

Probe `/training-material/api/swagger.json` and require a JSON content type; treat a rejected probe as "not proxied"; don't throw on a second click while the probe is running. Three Playwright tests under `test/integration_selenium` cover proxied, unproxied and failed-probe, on a shared `tutorial_mode` navigation component, and the admin doc describes the new check.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the blank tutorial-mode frame on every unproxied 26.2 server</li><li>CI now tells the fixed webhook from the broken one: the unproxied test fails on the `release_26.2` webhook at its own assertion</li><li>First coverage of click-to-run through a proxied GTN, in a commit that can be split out</li><li>Works for development and production GTN builds, which the original `topics.json` probe did not</li><li>`script.js` changes are confined to the check and `showOverlay()`, about 20 lines</li></ul> | <ul><li>All three tests are Playwright-only</li><li>The second-click guard has no test (scope 4)</li><li>Two selectors lean on incidental markup (scope 2)</li></ul> |

## 2. DOM decoration in the webhook for tests (not recommended here)

Add `data-description="gtn click to run unavailable"` to the message span and `data-proxied="true|false"` to `#gtn-container`, and point the tests at those in place of the docs-link `href` match and the iframe `src`.

| Pros | Cons |
| --- | --- |
| <ul><li>Selectors would say what they mean; `click_to_run_unavailable` currently breaks if the docs link moves</li><li>`data-proxied` would let both modes be asserted the same way</li><li>A few characters each</li></ul> | <ul><li>No reliability gain: the E2E polish pass found the current selectors unambiguous</li><li>Asserting on the iframe `src` is the stronger check. It is the thing the user sees; `data-proxied` would only restate the webhook's own decision</li><li>`data-proxied` goes in the overlay template, outside the check this fix is about, and adds shipped markup that exists only for tests</li><li>If the docs link moves the test fails loudly at one selector, which is a cheap failure</li></ul> |

<details>

The `data-description` half is the more defensible of the two, since the message text is assigned inside the check's own branch. It still buys nothing a reviewer would ask for, and it fits better in a follow-up that adds more tutorial-mode coverage (scope 7), where the selectors for the rest of the overlay would be settled together.

</details>

## 3. Retry in `tutorial_mode_activate` (not recommended)

Have the helper click the masthead button again until `#gtn-screen` appears, in case a click lands before the webhook has replaced the masthead link.

| Pros | Cons |
| --- | --- |
| <ul><li>Four tests now go through the helper</li></ul> | <ul><li>The test review traced the ordering and found no race: the webhook script runs before Vue renders `#gtn`, and its `MutationObserver` swaps the link before a click can be dispatched</li><li>Nothing has flaked, here or in the older Selenium-suite test that has used the helper for years</li><li>A retry would hide the failed-probe bug's symptom, which is exactly an overlay that never opens</li></ul> |

The last point is the decisive one: on the fix commit without the fallback, the failed-probe test fails at this wait. A retry loop would only make that failure slower and less clear.

## 4. Test for the second-click guard (not recommended)

Hold the probe request open with a delayed route, click the masthead button twice, and assert that no page error is raised and the overlay opens once.

| Pros | Cons |
| --- | --- |
| <ul><li>Would cover the one changed line with no test</li></ul> | <ul><li>The guard changes nothing a user sees: before it, the second click logged a `TypeError` and the overlay still opened when the probe finished</li><li>The framework has no page-error assertion for Playwright; `assert_no_error_message` checks Galaxy's UI alerts, and the console-log capture is Selenium-only. The test would need new infrastructure for a three-line guard</li><li>A fourth Galaxy-backed browser test and a timing-dependent route</li></ul> |

A one-off manual check (two quick clicks with the network throttled, console stays clean) is proportionate.

## 5. Parse the media type instead of matching "json" (not recommended)

Split the content type on `;`, trim, and accept only `application/json` or a `+json` suffix.

| Pros | Cons |
| --- | --- |
| <ul><li>Would reject `text/html; profile="json"` and the like</li></ul> | <ul><li>No known source of such a header: Galaxy's fallback answers `text/html; charset=utf-8`, and usegalaxy.org, test.galaxyproject.org and the GTN serve `application/json`</li><li>A stricter parse is a new way to lose click-to-run silently on a proxy that labels the file unusually (`text/json`, for instance)</li><li>More code in the check for no observed case</li></ul> |

## 6. Contract: drop the fallback commit (not recommended)

Land only the baseline tests and the fix, leaving a rejected probe to behave as on `release_26.2`.

| Pros | Cons |
| --- | --- |
| <ul><li>The PR would be strictly the regression</li></ul> | <ul><li>The fallback is the same decision with one more way to say no, and it has a test that fails without it</li><li>John approved it as part of the expansion; nothing learned since argues against it</li><li>If a reviewer wants it apart, decomposition 3 above does that without dropping it</li></ul> |

## 7. Wider tutorial-mode coverage and tidying of `script.js` (follow-up)

Tests for the rest of tutorial mode (workflow buttons, the upload button, resuming at the stored location, external links opening in a new tab, Escape and click-outside to close), plus small tidying such as declaring `clean` and caching the `gtn-embed` lookups.

| Pros | Cons |
| --- | --- |
| <ul><li>The stub and component added here make these tests cheap to write</li><li>Several of those behaviours were fixed recently on `release_26.2` (#23950, #23952) with no browser coverage</li></ul> | <ul><li>None of it bears on the proxy check; it would turn a regression fix into a general tutorial-mode PR</li><li>It reworks parts of `script.js` this branch otherwise leaves alone, which makes the fix harder to review and to merge forward</li><li>Nothing there is known to be broken</li></ul> |

Worth a follow-up branch once this lands. The DOM decoration in scope 2 belongs with it.

## Notes for the hand-off

- `index.md` still describes the branch as one commit probing `api/topics.json` and blocked on the first scope decision.
- Fact for the PR description, carried from the first evaluation: this is a 26.2 regression (#22136 introduced the client catch-all; `release_26.1` returns a real 404), so `release_26.2` is the right target and no backport is needed.
