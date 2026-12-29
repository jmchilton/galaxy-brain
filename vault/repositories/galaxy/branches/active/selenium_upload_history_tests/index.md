---
upstream_base_branch: dev
---
# Upload and history UI tests

- [Open PR](https://github.com/jmchilton/galaxy/compare/dev...jmchilton:galaxy:selenium_upload_history_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_upload_history_tests)

## Status

Extracted from `galaxy_ui_driver` and rebased onto `dev`; hardening is under way.

No PR.

CI has not run.

## Scope

Four E2E tests from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md), one per commit: an inactive user's upload failing with the activation error, pasting with Spaces→Tabs, several local files picked in one selection, and archiving the current history.

Was stacked on [`selenium_standalone_package`](../../merged/selenium_standalone_package/index.md) ([#25559](https://github.com/galaxyproject/galaxy/pull/25559)), which moved the upload helpers these tests use. That merged as `bdcf3575aba` on 2026-12-29 and the branch is rebased onto `dev`.

## Decisions

- 2026-12-29, John (relayed by `gx_standing`): accept scope expansions that keep the branch mostly new tests and test infrastructure. No product behavior changes beyond selectors.
