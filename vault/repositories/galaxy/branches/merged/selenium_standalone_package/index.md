---
upstream_base_branch: dev
child_branches: selenium_upload_history_tests
pr: 25559
pr_title: "Let scripts upload and navigate through `galaxy.selenium` without the test framework"
---
# selenium_standalone_package

- [PR #25559](https://github.com/galaxyproject/galaxy/pull/25559)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_standalone_package)

## Status

Merged to `dev` 2026-12-29 as `bdcf3575aba`, head `961cb7cc937`.

[#25559](https://github.com/galaxyproject/galaxy/pull/25559) is merged; every point of mvdbeek's 2026-12-28 review was fixed and answered first.

CI on `961cb7cc937` passed except `test_build_data_input_with_default_location`, which was broken on `dev` and is fixed there by #25592.

## Pull request

- [Description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)

## Decisions

John accepted both additions [the scope evaluation](scope_evaluation.md) recommended (relayed by `gx_standing`, 2026-12-27):
- `c84c52f831c`, the collection-upload hid fix from `galaxy_ui_driver` (`9ba1f01da04` there);
- `6cb54696d8d`, a "Using it outside the test suite" section in `packages/selenium/README.rst`.

mvdbeek's review (2026-12-28), nothing pushed back on:
- `08b13d68158`: hids are predicted from the history's `hid_counter`. It comes from `history/current_history_json`; the `api/histories/{id}?keys=hid_counter` route from the review returns `{}`.
- `bf55fefe4d9`: deferred links are waited on as `deferred`.
- `bf0181de2d4`: `galaxy_url` keeps the prefix for a path with a leading slash.
- `961cb7cc937`: `cli.DriverWrapper` has the upload helpers.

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

Pulled out of [`galaxy_ui_driver`](../../active/galaxy_ui_driver/index.md) per [the upstreaming plan](../../../../../projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md). `galaxy_ui_driver` was restacked onto it and now sits on `dev`.
