Run via gpt-6.3-astra at none effort.

Codex confirmed three defects in the fetch chain; none is acted on yet because the branch is parked on a scope decision. The first (no `.catch`) is part of the recommended expansion in [scope_evaluation.md](scope_evaluation.md), and the other two are one-line changes that would go in with it.

Not acted on:

- **Rejected probe leaves tutorial mode dead** (confirmed; older than this branch). Waiting on the scope decision.
- **Content type compared case-sensitively** (confirmed; introduced by this branch). `application/JSON` would be read as "not proxied". Fix is `.toLowerCase()` before `includes("json")`; do it with the expansion.
- **Second click during the probe throws in `showOverlay()`** (confirmed; older than this branch). Only a console error, and the frame still opens when the probe returns. Give `showOverlay()` the same null guard `removeOverlay()` has if the file is being edited anyway.

Nothing was refuted.

Codex's sandbox could not run commands on this host, so the diff, the whole of `script.js`, the Selenium test and the admin doc were pasted into the prompt. It reviewed those statically and did not read other Galaxy code.

## Details

### P1: a rejected proxy probe permanently disables tutorial mode until page reload

`config/plugins/webhooks/gtn/script.js:99`. The chain handles non-2xx responses but has no rejection handler. `gtnWebhookLoaded` is set to `true` at line 92 before the probe resolves, and the container is only inserted at line 126. If the request rejects (connection reset, offline), nothing is inserted, and every later click calls `showOverlay()` on a missing container and throws at line 16. Same behaviour on `release_26.2` before this commit.

### P2: case-sensitive content-type matching rejects valid JSON responses

`script.js:101`. `response.headers.get("content-type")` returns the value as the server sent it, and media type names are case-insensitive. A local GTN answering `Content-Type: application/JSON` would be treated as unproxied and lose click-to-run. The public GTN and the usegalaxy.org, .eu and test proxies all send lower case.

### P2: a second click during the probe dereferences a missing overlay

`script.js:92`. Between the first click and the probe's response the click handler takes the `showOverlay()` branch, which throws because `#gtn-container` does not exist yet. Same behaviour on `release_26.2` before this commit.
