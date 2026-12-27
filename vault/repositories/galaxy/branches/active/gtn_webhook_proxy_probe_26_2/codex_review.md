Run via gpt-6.3-astra at none effort.

Codex reviewed the re-scoped branch and reported three findings; I fixed two and declined one. Its three findings from the first round are all fixed on the branch as well.

Not acted on:

- **Content-type check accepts any header containing "json"**, such as `text/html; profile="json"`. Nothing in front of Galaxy sends that for a missing path, and Galaxy's own answer is `text/html; charset=utf-8`. Parsing the media type would add code for a case with no known source.

Codex's sandbox still cannot run commands on this host, so the diff and the main files were pasted into the prompt; it read other Galaxy files from GitHub. It reviewed head `8938bf93b03`, before the fixes below.

## Details

### P2, fixed: the proxy stub accepts nonexistent JSON endpoints

`test/integration_selenium/test_tutorial_mode.py`. The proxied stub answered JSON for every path ending in `.json`, so a mistyped probe URL in the webhook would have left all three tests passing. The stub now answers only `/training-material/` and `/training-material/api/swagger.json`, and 404s the rest.

### P3, fixed: the existing tutorial-mode test duplicates the frame navigation and navbar wait

`lib/galaxy_test/selenium/test_tutorial_mode.py` kept its literal `#top-navbar` and `in_frame("gtn-embed")`. Both suites now go through `tutorial_mode_embed()` on `NavigatesGalaxy` and the `tutorial_mode.gtn_navbar` component.

### P2, declined: the proxy check accepts non-JSON media types containing "json"

`config/plugins/webhooks/gtn/script.js`. See above.

### First round (head `3e8ca7e2c30`), all fixed

- A rejected probe left tutorial mode dead until reload: the probe's rejection is now treated as "not proxied", with a test.
- Content type compared case-sensitively: lower-cased before the check.
- A second click during the probe threw in `showOverlay()`: it now returns quietly until the overlay exists.

The first-round debrief is in [earlier_drafts/1/codex_review.md](earlier_drafts/1/codex_review.md).
