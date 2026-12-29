---
upstream_base_branch: dev
child_branches: galaxy_ui_driver
pr: 25559
pr_title: "Let scripts upload and navigate through `galaxy.selenium` without the test framework"
---
# selenium_standalone_package

- [PR #25559](https://github.com/galaxyproject/galaxy/pull/25559)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_standalone_package)

## Status

Head `6cb54696d8d` on `dev`, approved by John 2026-12-27; see [the polish debrief](polish_debrief.md), which has three open questions, and [the hardening debrief](implementation_debrief.md).

[#25559](https://github.com/galaxyproject/galaxy/pull/25559) opened 2026-12-27, not draft, on John's launch approval; on 2026-12-29 it conflicts with `dev` and mvdbeek's 2026-12-28 review (nothing blocking) is unanswered. Its Human Review section names the pre-hardening head `bb1add2eeba`; an earlier check found 54 of the 146 hunks at `6cb54696d8d` not in John's recorded review.

Fork CI on `6cb54696d8d` passed except macOS startup, where neither test job got a runner (unrelated). The pre-hardening head `fd70665756a` is kept as `selenium_standalone_package_backup_2026_12_27`.

## Pull request

- [Description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)

## Decisions

John accepted both additions [the scope evaluation](scope_evaluation.md) recommended (relayed by `gx_standing`, 2026-12-27):
- `c84c52f831c`, the collection-upload hid fix from `galaxy_ui_driver` (`9ba1f01da04` there);
- `6cb54696d8d`, a "Using it outside the test suite" section in `packages/selenium/README.rst`.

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

Pulled out of [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) per [the upstreaming plan](../../../../../projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md). `galaxy_ui_driver` is stacked on this branch and needs a restack onto `6cb54696d8d`, dropping its `9ba1f01da04`; the debriefs list what changed under it.

[#24137](https://github.com/galaxyproject/galaxy/pull/24137) conflicts in `lib/galaxy/selenium/cli.py`, `context.py`, `test/unit/selenium/test_context.py` and `test_has_driver.py`.
