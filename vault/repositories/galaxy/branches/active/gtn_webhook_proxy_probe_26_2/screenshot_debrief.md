Screenshots successfully obtained.

Taken 2026-12-27 with Playwright (headless Chromium), Galaxy at the root URL and no GTN proxy configured. The first three come from the new tests in `test/integration_selenium/test_tutorial_mode.py`, where both GTN sites are stubbed with a two-line page; the last comes from the existing `lib/galaxy_test/selenium/test_tutorial_mode.py` against the real public GTN. They are in `screenshots/`.

| File | Shows |
| --- | --- |
| `tutorial_mode_real_gtn.png` | The fix as a user sees it: tutorial mode on an unproxied server shows the public GTN home page, with "Click to run unavailable." under the frame. On `release_26.2` this frame shows Galaxy's "Page not found" and the test times out. |
| `tutorial_mode_release_26_2.png` | The bug, added during polish: the same click on the `release_26.2` webhook, ten seconds later. The frame holds a second copy of Galaxy showing "Page not found". Taken with a one-off Playwright script against a Galaxy started with the base `script.js`. |
| `tutorial_mode_unproxied.png` | The same case in the new test, with the stubbed public GTN in the frame and the "Click to run unavailable." message. |
| `tutorial_mode_proxied.png` | A stubbed GTN served from `/training-material/` on Galaxy's host: the frame shows it and there is no "unavailable" message. |
| `tutorial_mode_proxied_tool_form.png` | After clicking the tool button in the proxied GTN: the overlay is gone and the `environment_variables` tool form is open. |

The stub page is deliberately bare, so the three test screenshots show a mostly white frame. `tutorial_mode_real_gtn.png` is the one to look at for the fix.

No test changes were needed to record these; the screenshot calls were added during E2E polish.
