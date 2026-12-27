---
upstream_base_branch: dev
child_branches: galaxy_ui_driver
---
# selenium_standalone_package

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_standalone_package?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_standalone_package)

## Status

Hardened 2026-12-27 and parked on a scope decision: 14 commits on `dev` `7a37cb6d63d`, head `397e9950a31`, 62 files, +463/−261; not polished. See [the debrief](implementation_debrief.md).

No PR.

Fork CI has not run on `397e9950a31` yet; it was green on the pre-hardening head `fd70665756a`, kept as `selenium_standalone_package_backup_2026_12_27`.

## Decision needed

[The scope evaluation](scope_evaluation.md) recommends a modest expansion before polish:
- fold in `9ba1f01da04` from `galaxy_ui_driver` (a collection upload counts as one new history item in `start_for_uploaded_hids`, with `test_upload_pair`);
- add a "Using it outside the test suite" section to `packages/selenium/README.rst`.

Accept both, either, or neither; polish starts after.

## Scope

Makes `galaxy.selenium` usable outside the test suite:
- the Upload Activity helpers move to `galaxy.selenium.upload_activity_helpers`, typed, and every `GalaxySeleniumContext` includes `UsesUploadActivity`, so test classes drop the mixin;
- workflow extraction step helpers and `workflow_run_wait_for_ok` move into `NavigatesGalaxy`; the toggle helpers wait for the card instead of sleeping;
- new `extract_workflow_rename_input`, with a `data-input-hid` attribute and an E2E test;
- public `playwright_locator`, uploaded hids (`start_for_uploaded_hids`, `start_and_wait_for_uploaded_hids`) and `sub_components`;
- `resolve_component(path)` returns Targets, including labels and text;
- docstrings on methods used outside the tests;
- `galaxy_url` keeps a path prefix.

Pulled out of [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) per [the upstreaming plan](../../../../../projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md). `galaxy_ui_driver` is stacked on this branch and needs a restack onto `397e9950a31`; the debrief lists what changed under it.

[#24137](https://github.com/galaxyproject/galaxy/pull/24137) will conflict in `lib/galaxy/selenium/cli.py`, `context.py` and `test/unit/selenium/test_context.py`.
