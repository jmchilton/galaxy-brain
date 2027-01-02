# Polish of the browser tests

Run via Claude Opus 5.6 at low effort.

Nothing needed a change. Since the [first round](../1/polish_e2e_tests_debrief.md), two of the three tests also read the alert with the ignored columns, and take their screenshot with it. Both use new entries in `navigation.yml`, which find the alert by its description, and wait for its text.

All seven workbook mapping tests and the two others pass with Playwright and with Selenium.
