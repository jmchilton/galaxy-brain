Run via claude-fable-5-2 at high effort.

The three tutorial mode tests already used navigation.yml components and waits throughout, so the polish was a shared `_embed_url()` helper and a screenshot of the tool form the proxied test opens; two DOM decorations are proposed for `script.js` but not made.

## Checklist

- **Selectors.** Every selector goes through the `tutorial_mode` component in `navigation.yml`. The one literal left is the frame id in `tutorial_mode_embed()` (`in_frame("gtn-embed")`), which matches how `main_panel()` and `visualization_panel()` name their frames. Passing the `embed` element to `in_frame` would remove it, but that path can't be checked under Selenium on this host and the older Selenium test shares the helper.
- **Shared abstractions.** `tutorial_mode_activate()` and `tutorial_mode_embed()` are on `NavigatesGalaxy` and used by both suites. The embed URL was read the same way in two places in the new file and is now `_embed_url()` on the test class; it stays there because nothing else needs it.
- **Sleeps.** None. Each step waits on a component (`screen`, `embed`, `proxied_gtn_body`, `overlay` hidden, `tool_form.execute`).
- **Screenshots.** These are the only tests of tutorial mode at the root URL. They capture `tutorial_mode_proxied`, the new `tutorial_mode_proxied_tool_form`, and `tutorial_mode_unproxied`. The failed-probe test shows the same screen as the unproxied one and takes none.
- **Client refactoring.** Not applicable: the branch targets `release_26.2` and the webhook is a standalone script.

## DOM decoration proposed, not made

`script.js` was off limits for this pass. Two attributes would make the selectors say what they mean:

- `data-description="gtn click to run unavailable"` on the `<span>` holding the "Click to run unavailable" message. `click_to_run_unavailable` currently matches `#gtn-header a[href*="special_topics/gtn"]`, which breaks if the docs link moves.
- `data-proxied="true"` or `"false"` on `#gtn-container`. The tests infer the mode from the iframe's `src`; the attribute would let both modes be asserted with `assert_data_value`.

Neither is needed for the tests to be reliable; the current selectors are unambiguous today.

## Final run

With the changes uncommitted on head `be1951d96ec`, `test/integration_selenium/test_tutorial_mode.py` ran once under Playwright headless on 2026-12-27: 3 passed in 76s, and the three screenshots were written.
