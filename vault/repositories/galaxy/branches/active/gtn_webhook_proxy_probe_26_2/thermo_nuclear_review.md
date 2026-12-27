Run via claude-fable-5-2 at high effort.

The review found no structural problem and made three optional suggestions; I applied all three. The reviewer ran read-only and reported to the coordinator.

- **Named the probe.** The `fetch` and its handlers are now `gtnIsProxied()`, above `addIframe()`. The function arrives in the fix commit and gains its rejection handler in the fallback commit.
- **Frame id constant.** `tutorial_mode_embed()` uses `GTN_EMBED_FRAME_ID`, next to the two existing frame constants.
- **Proxied test asserts the public GTN was never contacted.**

Not acted on: nothing. The reviewer also considered and rejected folding `showOverlay()` and `removeOverlay()` together, and moving where `gtnWebhookLoaded` is set, as edits to base code for a few lines saved.

## Details

Reviewed `origin/release_26.2...HEAD` at `4faf39e52ea` (three commits, six files, +167/-10). `ruff check` passes on the three Python files.

### Against the approval bar

- **File size.** No file crosses 1000 lines. `navigates_galaxy.py` was already 4021 lines and gains 6; `script.js` is 298.
- **Branching growth.** `script.js` gains one guard (`showOverlay()`) and no new branch in `addIframe()`: the existing `if (!response.ok)` became `if (!proxied)`, with the decision moved into the preceding handler. The condition count in the busy function is unchanged.
- **Wrappers and indirection.** `tutorial_mode_embed()` is a one-line wrapper over `in_frame()`, but it follows `main_panel()` and `visualization_panel()` and has two callers in two suites. `_answer_as_galaxy` and `_fail_request` are one-line functions that exist to name the three cases at the call site (`on_galaxy=_answer_as_gtn` / `_answer_as_galaxy` / `_fail_request`); lambdas would be shorter and say less.
- **Canonical layer.** Selectors are in `navigation.yml`, page operations on `NavigatesGalaxy`, and the test-only pieces (`_embed_url`, `_route_training_material`, the stub page) stay in the test file. The route handling follows `test_sse_reconnect.py`, the one other `page.route()` user.
- **Silent fallback.** The rejection handler turns a failed request into "not proxied". That is the stated behavior, it has a comment and a test, and it catches only the fetch's own rejection, not errors from the handlers after it.

### 1. The probe could be a named function (optional)

`config/plugins/webhooks/gtn/script.js:100-113`. `addIframe()` is a 150-line function that owns the probe, the URL choice, the DOM insertion and the click wiring. The branch's edit is the one part that separates cleanly:

```js
// Whether this server proxies the GTN at /training-material/. Galaxy serves its client page for
// unknown paths, so a 200 isn't enough: ask for a JSON file that every GTN build includes.
function gtnIsProxied() {
    return fetch("/training-material/api/swagger.json").then(
        (response) => {
            const contentType = (response.headers.get("content-type") || "").toLowerCase();
            return response.ok && contentType.includes("json");
        },
        // A failed request also means no usable proxy.
        () => false
    );
}
```

with `addIframe()` reduced to:

```js
// With a proxied GTN we can opt in the fancy click-to-run features.
// Otherwise we fallback to displaying the real GTN.
gtnIsProxied()
    .then((proxied) => {
```

This stays inside the probe, which is the part of the file the branch is allowed to change. It is not required: the inline form reads top to bottom and a release-branch fix benefits from a small diff in this file. If taken, the function belongs in the fix commit and the rejection handler in the fallback commit.

### 2. `showOverlay()` guard

`script.js:15-21`. The guard exists because `gtnWebhookLoaded` is set before the overlay is in the page. A tidier state model (set the flag when the overlay is inserted, or keep the probe's promise and chain clicks onto it) would remove the guard, but it means editing `addIframe()` and the click handler outside the probe, and the guard now mirrors `removeOverlay()` exactly. Folding the two into one `setOverlayVisibility()` would touch base code for a three-line saving. Leave as is.

### 3. Frame id literal (optional)

`lib/galaxy/selenium/navigates_galaxy.py:3906`. `main_panel()` and `visualization_panel()` use `GALAXY_MAIN_FRAME_ID` and `GALAXY_VISUALIZATION_FRAME_ID` (lines 92-93). For symmetry, add `GTN_EMBED_FRAME_ID = "gtn-embed"` at line 94 and use it at 3906. The id is also in `navigation.yml` as `embed: '#gtn-embed'`; the polish debrief already explains why the helper doesn't go through the component.

### 4. Proxied test and the public GTN (optional)

`test/integration_selenium/test_tutorial_mode.py`. `_route_training_material()` records every request to the public GTN in `self._public_gtn_requests`, but only `_assert_public_gtn_shown()` reads it. The proxied test could close with:

```python
assert not self._public_gtn_requests, "a proxied GTN should not load the public site"
```

after the `with self.tutorial_mode_embed():` block (line 75). It makes the recorded list earn its keep in all three tests and pins that the proxied path stays on Galaxy's host.

### Clean

- `navigation.yml`: the `tutorial_mode` block matches the layout of `masthead` above it, and `${tool_id}` uses the file's existing template syntax.
- The older Selenium-suite test now shares both helpers and has no literal selectors left.
- The admin doc states the probe as the code performs it and adds the one deployment fact (the location belongs at the host root) that the tests' module docstring also relies on.
