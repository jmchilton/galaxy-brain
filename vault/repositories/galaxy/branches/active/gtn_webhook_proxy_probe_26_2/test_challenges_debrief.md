Run via claude-fable-5-2 at high effort.

The branch has no unit tests and adds three Playwright-only browser tests; all three held up, and the only changes are a shared `_embed_url()` helper and one more screenshot.

Not acted on:

- **No unit test for the probe.** `script.js` is an untranspiled webhook with no module boundary to import, and the behaviour depends on what Galaxy's own server answers for an unknown path. The browser tests cover it at the right layer.
- **No test for a second click while the probe is still running** (the `showOverlay()` guard in the fallback commit). It would need a route that holds the probe open and an assertion on console errors, for a guard that is three lines long. A one-off check is enough: click the masthead button twice quickly with the network throttled and confirm the console stays clean.
- **Early-click race in `tutorial_mode_activate`**, raised by the earlier review. It isn't a race. `appendScriptStyle` injects the webhook as an inline script, which runs before Vue renders the `#gtn` item, and the webhook's `MutationObserver` swaps the link in a microtask as soon as it is inserted, before any click can be dispatched. No retry was added.
- **Stub answer for `api/swagger.json` in the baseline commit**, which the base webhook never requests. Kept so the baseline test doesn't change in the fix commit.
- **Failed-probe test without the fallback fails inside `tutorial_mode_activate`**, at the wait for `#gtn-screen`, not at an assertion in the test body. That wait is the visible symptom of the bug (the overlay never opens), so it is the right place to fail.

## Details

### Unit tests

None on the branch, and none added. The items in the process about mocks, dataclasses and layout faking don't apply.

### API/integration helpers

The tests make no direct HTTP calls. The older `lib/galaxy_test/selenium/test_tutorial_mode.py` calls `api_get("webhooks")` once, unchanged by the branch.

### E2E tests

`test/integration_selenium/test_tutorial_mode.py` follows `doc/source/dev/writing_tests.md`: it lives in `integration_selenium` because it needs Galaxy at the root URL, uses `@selenium_test`, `ensure_registered`, navigation.yml components and `NavigatesGalaxy` helpers, and gates on `@playwright_only` with a reason. CI runs this directory under Playwright (`.github/workflows/integration_selenium.yaml`), so the tests are not skipped there.

Changes:

- `_embed_url()` replaces the same `urlparse(... .get_attribute("src"))` expression in the proxied test and in `_assert_public_gtn_shown`.
- The proxied test takes a `tutorial_mode_proxied_tool_form` screenshot once the tool form is open, so the click-to-run result is recorded as well as the overlay.

### Baseline and failing-first

Reasoned against each version of `script.js`, and consistent with the runs recorded on 2026-12-27:

| Test | Commit | release_26.2 webhook | Fix commit's webhook | Head |
|---|---|---|---|---|
| `test_proxied_gtn_runs_tools` | baseline | passes | passes | passes |
| `test_unproxied_gtn_opens_public_site` | fix | fails at `embed_url.hostname == PUBLIC_GTN_HOST` | passes | passes |
| `test_failed_proxy_check_opens_public_site` | fallback | fails | fails at the wait for `#gtn-screen` | passes |

The old probe gets Galaxy's client page with a 200 for `/training-material/`, treats the GTN as proxied and writes a relative `src`, so the unproxied test fails at its own hostname assertion. With the fix but not the fallback, the aborted request rejects, no overlay is ever inserted, and the failed-probe test times out waiting for it.

### Final run

With the changes uncommitted on head `be1951d96ec`, `test/integration_selenium/test_tutorial_mode.py` ran once under Playwright headless on 2026-12-27: 3 passed in 76s, and the three screenshots were written.
