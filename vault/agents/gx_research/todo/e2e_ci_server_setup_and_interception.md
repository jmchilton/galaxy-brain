# Component - E2E Tests - Writing

Update `vault/research/Component - E2E Tests - Writing.md`. Add how the CI workflows serve Galaxy and drive the browser for each E2E suite: which set `GALAXY_CONFIG_GALAXY_URL_PREFIX` (`selenium.yaml`, `playwright.yaml`) and which serve at the root URL (`integration_selenium.yaml`), which driver backend each uses, and what that means for code that requests absolute paths outside the prefix. Add browser-side network stubbing with `page.route()` under `@playwright_only`, using `test/integration_selenium/test_sse_reconnect.py` as the precedent. Leave out the rest of the note.

## Why

A GTN webhook bug was invisible to CI because the browser suites serve Galaxy under `/galaxypf`, where the broken request got a real 404. The note covers `@playwright_only` but not URL prefixes per suite or request stubbing.

## Requested by

- vault/repositories/galaxy/branches/active/gtn_webhook_proxy_probe_26_2/: where to put browser tests that CI can fail, and how to stub `/training-material/**`
