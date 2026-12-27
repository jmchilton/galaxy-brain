Run via claude-fable-5-2 at high effort.

**Expand, modestly.** Keep the probe fix as it is and add three small things to the same PR: a browser test under `test/integration_selenium` that catches the bug in CI, a `.catch` so a failed probe also falls back to the public GTN, and a two-sentence update to `doc/source/admin/special_topics/gtn.md`. Don't change how Galaxy answers unknown paths, don't add URL-prefix handling to the script, and leave the probe as a GET.

The fix itself is three lines and correct in scope. The expansion is there because nothing in CI can currently tell the fixed webhook from the broken one, and the proxied (click-to-run) path has no test at all despite several recent fixes to it on `release_26.2` (#23950, #23952 and three follow-up commits).

One fact for the PR description: this is a 26.2 regression, not an old bug. `release_26.1` and earlier only serve the client for registered client routes, so `/training-material/` was a real 404 there. The catch-all arrived with #22136 (`ac6115b7f86`, then `1b8e21cfd81` and `5dd28f4224a`), which is only on `release_26.2` and `dev`. `release_26.2` is the right target and no backport is needed.

The branch is under 100 lines, so there is no decomposition section.

## 1. As implemented

Probe `/training-material/api/topics.json` instead of `/training-material/` and require a JSON content type before treating the GTN as proxied.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the user-visible bug on every unproxied 26.2 server</li><li>Three lines, trivially reviewable</li><li>Checked against usegalaxy.org, .eu, test and the GTN itself</li></ul> | <ul><li>No CI run distinguishes it from the broken webhook, so the next change to the catch-all or the script can break it again unnoticed</li><li>The admin doc still describes the old check</li><li>A rejected probe still leaves tutorial mode dead (scope 3)</li></ul> |

## 2. Add a test that fails in CI without the fix (recommended)

Add a test class in `test/integration_selenium` that opens tutorial mode and asserts on the iframe `src` and the "Click to run unavailable" message. One test uses the real server (unproxied case); a second stubs `/training-material/**` with `page.route()` to cover the proxied case.

| Pros | Cons |
| --- | --- |
| <ul><li>`integration_selenium.yaml` sets no `GALAXY_CONFIG_GALAXY_URL_PREFIX`, so Galaxy is at the root URL there and the unproxied test fails on the old webhook</li><li>The stubbed test is the first coverage of the proxied branch (iframe URL, `galaxy-proxy-active`, a `data-tool` button)</li><li>`page.route()` and `@playwright_only` already have a precedent in `test_sse_reconnect.py`</li><li>Asserting on `src` needs no response from training.galaxyproject.org</li></ul> | <ul><li>The stubbed test is Playwright-only</li><li>Roughly 60-80 lines of test for a 3-line fix</li><li>One more integration_selenium class, so one more Galaxy start-up in that job</li></ul> |

<details>

- Why not fix `lib/galaxy_test/selenium/test_tutorial_mode.py` instead: `selenium.yaml` and `playwright.yaml` both set the `/galaxypf` prefix, and the script's absolute `/training-material/` path lands outside the mounted app, a real 404. No assertion in that suite can see the bug. Keep that test as it is.
- The stubbed proxied test passes on the old webhook too (the stub returns 200 for everything), so under the Baseline Tests rule it goes in its own "Baseline tests" commit ahead of the fix. The unproxied test fails before the fix and goes with it.
- Stub the public GTN in the unproxied test as well (fulfil `https://training.galaxyproject.org/**` with an empty page) so the test does not depend on the network.
- To verify when implementing: that the `gtn` webhook is loaded under the integration_selenium driver. `lib/galaxy_test/api/test_webhooks.py` expects it under the default test config, and both use `functional_test_webhooks_dir()`, so it should be.
- A client-side unit test is not an option: webhook scripts live in `config/plugins/webhooks` and are outside vitest.

</details>

## 3. Fall back when the probe request fails (recommended)

The `fetch(...)` chain has no `.catch`. If the request rejects, `gtnWebhookLoaded` is already `true` and no container was inserted, so every later click on the masthead button throws in `showOverlay()`. Treat a rejection as "not proxied".

| Pros | Cons |
| --- | --- |
| <ul><li>Same decision the commit touches: one more way the probe can say no</li><li>A few lines; the fallback branch already exists</li></ul> | <ul><li>Rare in practice: a same-origin fetch seldom rejects, and 502s (usegalaxy.org.au, .fr) already resolve and fall back</li><li>Needs the not-proxied branch pulled into a small function or the check restructured</li></ul> |

## 4. Update the admin doc (recommended)

`doc/source/admin/special_topics/gtn.md` says the webhook checks whether `/training-material/` is accessible. Say instead that it looks for the GTN's `api/topics.json` there, and that the `location` block belongs at the host root even when Galaxy runs under a URL prefix.

| Pros | Cons |
| --- | --- |
| <ul><li>The webhook's own "Click to run unavailable" message links to this page</li><li>Tells an admin with a partial or local GTN copy what must be served</li><li>Two sentences</li></ul> | <ul><li>None of note</li></ul> |

<details>

Not verified: that a locally built GTN site includes `api/topics.json`. It is generated by the GTN's Jekyll build and the public site and all proxying servers have it, but worth one look before the doc promises it for local deployments.

</details>

## 5. URL-prefix handling in the script (not recommended)

Make the probe and iframe URLs relative to Galaxy's root (`Galaxy.root`) rather than absolute.

| Pros | Cons |
| --- | --- |
| <ul><li>Would look consistent with other webhooks, which build API URLs from `Galaxy.root`</li></ul> | <ul><li>It would be wrong: the documented nginx `location /training-material/` is at the host root, and GTN pages reference their own assets by absolute `/training-material/` paths, so a GTN under the prefix would not render</li><li>The tool and workflow buttons already go through `Galaxy.router.push`, which handles the prefix</li></ul> |

The absolute paths are right as they are. The doc sentence in scope 4 covers the one thing an admin could get wrong.

## 6. Have Galaxy 404 for `/training-material/` or unknown paths (not recommended)

Change the server so the old probe would have worked: either carve `/training-material/` out of the client fallback or stop serving the client for unknown paths.

| Pros | Cons |
| --- | --- |
| <ul><li>Would also protect any other script that tests for a path by status code</li></ul> | <ul><li>Serving the client for unknown paths is the deliberate design of #22136; the server no longer knows the client's routes</li><li>A one-path carve-out in `lib/galaxy/web/framework/base.py` for a webhook is a hack in the wrong layer</li><li>Much riskier on a release branch than fixing the one consumer</li></ul> |

No other in-tree consumer of this pattern turned up: the other webhooks only call `Galaxy.root + "api/..."`, and API paths are excluded from the fallback.

## 7. HEAD request for the probe (not recommended, cheap either way)

Send `HEAD` so proxied servers don't download the 85.7 KB `topics.json` each time tutorial mode is first opened on a page.

| Pros | Cons |
| --- | --- |
| <ul><li>usegalaxy.org and .eu answer `HEAD` with `application/json` and no body</li><li>Galaxy's fallback also answers `HEAD` with HTML, so detection still works</li></ul> | <ul><li>Not a regression to fix: the old probe downloaded 103 KB of HTML, and the browser caches the JSON</li><li>A proxy or local server that mishandles `HEAD` would silently lose click-to-run</li></ul> |

## 8. Other issues in the touched file (not recommended here)

`clean = el.cloneNode(true)` assigns an undeclared global, and `getElementById("gtn-embed")` is repeated throughout the load handler.

| Pros | Cons |
| --- | --- |
| <ul><li>One-word fix for the global</li></ul> | <ul><li>Neither affects behaviour; tidying an unrelated part of the file adds review noise to a regression fix</li></ul> |

Adding `const` to `clean` is fine if the implementer is in the file anyway; nothing more.
