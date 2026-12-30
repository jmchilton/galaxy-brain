# Component - E2E Tests - Writing

Update `vault/research/Component - E2E Tests - Writing.md`, section "Playwright Compatibility". Add how the two backends behave differently behind the same `SmartTarget` and `NavigatesGalaxy` calls: what each counts as visible or displayed (including elements clipped by `overflow` or squeezed narrow), how element text is read, how a click picks its target and fails, and drag and drop. Trace each through `has_driver.py` and `has_playwright_driver.py`. Say which CI workflows run which backend on pull requests, and how to run the Selenium backend for a branch (`selenium.yaml` is weekly and dispatchable on a fork). Leave out the rest of the note; URL prefixes and request stubbing are in `e2e_ci_server_setup_and_interception.md`.

## Why

The note says `SmartTarget` methods work identically on both backends, and its incompatibility table lists only missing APIs. A test that passes PR CI under Playwright and fails under Selenium had nothing to start from.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/index.md: why a row element can be visible to one backend and not the other, and how to confirm a fix under Selenium.
- vault/repositories/galaxy/branches/active/selenium_tool_form_tests/: the form filler needs to know what `clear()` and `send_keys` do on each backend; Playwright clearing an empty multiselect search box dropped the last selected dataset.
- vault/repositories/galaxy/branches/active/issue_25633_paired_names_narrow_26_2/index.md: a test for clipped text in an AG Grid cell must fail on both backends, including when the clipping is partial or ends in an ellipsis.
