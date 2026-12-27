---
upstream_base_branch: dev
child_branches: galaxy_ui_driver
---
# selenium_standalone_package

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_standalone_package?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_standalone_package)

## Status

Hardened 2026-12-27 with the scope expansion applied, polishing in progress: 16 commits on `dev` `7a37cb6d63d`, head `500976102fa`, 63 files, +528/−266. See [the debrief](implementation_debrief.md).

No PR.

Fork CI on the first hardened head `397e9950a31` failed `test_run_apply_rules_tutorial` under Playwright (a `SmartTarget` reaching `playwright_locator()`); fixed in `a3489ae37d5`. Fork CI has not reported on `500976102fa` yet. The pre-hardening head `fd70665756a` is kept as `selenium_standalone_package_backup_2026_12_27`.

## Decisions

John accepted both additions [the scope evaluation](scope_evaluation.md) recommended (relayed by `gx_standing`, 2026-12-27):
- `a6445b2c82d`, the collection-upload hid fix from `galaxy_ui_driver` (`9ba1f01da04` there);
- `500976102fa`, a "Using it outside the test suite" section in `packages/selenium/README.rst`.

## Scope

Makes `galaxy.selenium` usable outside the test suite:
- the Upload Activity helpers move to `galaxy.selenium.upload_activity_helpers`, typed, and every `GalaxySeleniumContext` includes `UsesUploadActivity`, so test classes drop the mixin;
- workflow extraction step helpers and `workflow_run_wait_for_ok` move into `NavigatesGalaxy`; the toggle helpers wait for the card instead of sleeping;
- new `extract_workflow_rename_input`, with a `data-input-hid` attribute and an E2E test;
- public `playwright_locator`, uploaded hids (`start_for_uploaded_hids`, `start_and_wait_for_uploaded_hids`, one hid for a collection or composite upload) and `sub_components`;
- a README section on using the package outside the test suite;
- `resolve_component(path)` returns Targets, including labels and text;
- docstrings on methods used outside the tests;
- `galaxy_url` keeps a path prefix.

Pulled out of [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) per [the upstreaming plan](../../../../../projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md). `galaxy_ui_driver` is stacked on this branch and needs a restack onto `500976102fa`, dropping its `9ba1f01da04`; the debrief lists what changed under it.

[#24137](https://github.com/galaxyproject/galaxy/pull/24137) will conflict in `lib/galaxy/selenium/cli.py`, `context.py` and `test/unit/selenium/test_context.py`.
