Run via claude-fable-5-2 at high effort.

The review of the re-scoped branch found nothing serious. I acted on five of its ten points: a hostname assertion that could not fail, a public-GTN stub that could be bypassed unnoticed, the older Selenium test still using a literal selector, a coy comment in `script.js`, and heavy wording in the admin doc.

Not acted on:

- **Early-click race in `tutorial_mode_activate`** (older than the branch). A click that lands before the webhook swaps the masthead link opens no overlay. Three more tests now depend on the helper, but nothing has flaked; retry the click until `#gtn-screen` appears if CI shows it.
- **Baseline commit carries a stub branch only later commits use.** The `swagger.json` answer in the proxied stub is unused against the base webhook. Left in so the baseline test doesn't change in the fix commit.
- **Untyped route handlers.** Matches `test_sse_reconnect.py`, and importing Playwright types at module top would break Selenium-only environments.
- **Stale `index.md`** naming `api/topics.json`. Fixed with the status update, not as a review change.

The reviewer could not confirm that every GTN build includes `api/swagger.json`. I checked the GTN source: it is a static file under `api/` that `_config.yml` does not exclude, and the production-only API generator rewrites the same path.

## Details

Findings as returned, most significant first. Line numbers are from the head reviewed, `8938bf93b03`.

1. **Stale branch record.** `index.md` still says the webhook requests `api/topics.json`.
2. **`test/integration_selenium/test_tutorial_mode.py:60`, assertion that cannot fail.** `assert embed_url.hostname != PUBLIC_GTN_HOST` reads the raw `src` attribute under Playwright, which is relative, so `hostname` is always `None`. Now `assert not embed_url.netloc`.
3. **`test_tutorial_mode.py:95-101`, a missed stub would go unnoticed.** If the route glob stopped matching the public URL, the test would load the real training.galaxyproject.org, which also has `#top-navbar`, and still pass. The handler now records requests it served for the public host and the assertion requires one.
4. **`lib/galaxy/selenium/navigates_galaxy.py:3898-3901`, early-click race**, unchanged by the branch. The new `wait_for_and_click()` retries on stale elements during the swap but not on a click that succeeds on the old node.
5. **`lib/galaxy_test/selenium/test_tutorial_mode.py:23`, sibling consistency.** Still `wait_for_selector_visible("#top-navbar")`. Now uses `tutorial_mode.gtn_navbar` and the shared `tutorial_mode_embed()` helper.
6. **Baseline commit carries code only later commits use.**
7. **Untyped route handlers.**
8. **`script.js:103`, half-verified claim** that every GTN build includes `api/swagger.json`.
9. **`script.js:110`, comment tone.** Now "A failed request also means no usable proxy."
10. **`doc/source/admin/special_topics/gtn.md:12-16`, accurate but heavy.** Reworded as suggested.

Checks that came out clean: each commit is coherent on its own and each test fails without its fix for the right reason; the webhook loads under integration_selenium; one `page.route` registered before `home()` dispatches on host; no sleeps, and the waits are not racy; `tutorial_mode_activate` behaves the same for its other caller under both backends; the two-argument `.then` catches only the fetch rejection, and `url` and `message` are assigned on both branches.
