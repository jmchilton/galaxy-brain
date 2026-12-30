---
upstream_base_branch: dev
---
# Upload and history UI tests

- [Open PR](https://github.com/jmchilton/galaxy/compare/dev...jmchilton:galaxy:selenium_upload_history_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_upload_history_tests)

## Status

READY for review: implemented, re-scoped twice and hardened. Head `34860e93198`, twenty commits on `dev`. See the [implementation debrief](implementation_debrief.md).

No PR.

CI has not run, and the Selenium backend has not run; all tests pass under Playwright.

## Scope

Twelve E2E tests for the Upload panel and history archiving, one per commit, after eight commits of test-helper refactors and test hooks. Four tests came from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md): an inactive user's upload failing with the activation error, pasting with Spaces→Tabs, several local files picked in one selection, and archiving the current history. Two scope expansions added eight more: POSIX conversion off, Auto-decompress off, Spaces→Tabs on one pasted link, toggle-all Deferred, a remote file with row metadata, a deferred remote file, unarchiving, and the archived notice.

Alts: [`original_scope`](alts/original_scope.md) and [`first_expansion`](alts/first_expansion.md).

Was stacked on [`selenium_standalone_package`](../../merged/selenium_standalone_package/index.md) ([#25559](https://github.com/galaxyproject/galaxy/pull/25559)), which moved the upload helpers these tests use. That merged as `bdcf3575aba` on 2026-12-29 and the branch is rebased onto `dev`.

## Decisions

- 2026-12-29, John (relayed by `gx_standing`): accept scope expansions that keep the branch mostly new tests and test infrastructure. No product behavior changes beyond selectors.
