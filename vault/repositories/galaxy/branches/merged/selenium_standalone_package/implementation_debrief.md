# selenium_standalone_package: hardening debrief

**STATUS: READY.** Hardened and the scope expansion applied. The polish launch was blocked in my session, so polish has not started.

Head `500976102fa` on `jmchilton`, 16 commits on `dev` `7a37cb6d63d`, 63 files, +528/−266. The starting head `fd70665756a` is kept on `jmchilton` as `selenium_standalone_package_backup_2026_12_27`.

```
created .../differential-review/snapshots/20261227T173801Z-revision-500976102fa0.json
  revision @ 500976102fa0 vs origin/dev (merge-base 7a37cb6d63d3)
  since 20261227T130833Z-hardening-397e9950a314:
    commits: 5 same, 8 rebased, 1 changed, 2 new, 0 dropped
    hunks:   137 carried, 3 changed, 4 new, 0 dropped
    changed a3489ae37d55 Build Playwright locators for Targets in one public method (4 differing hunks)
    new     a6445b2c82d8 Count a collection upload as one new history item
    new     500976102fa0 Document driving Galaxy with galaxy.selenium outside the test suite
```

The debrief for the first hardened head `397e9950a31` is in [earlier_drafts/1](earlier_drafts/1/implementation_debrief.md).

## Since the first hardened head

- **Regression fix, folded into `a3489ae37d5`** (was `b00fb4f4322`). Fork CI on `397e9950a31` failed `TestLoggedInToolForm::test_run_apply_rules_tutorial` under Playwright with "Could not find child [0]". Hardening had routed `click()`, `find_elements()`, `is_displayed()`, `assert_disabled()` and `assert_absent_or_hidden()` through `playwright_locator()`, which treated anything that is not a `Target` as a tuple. A `SmartTarget` wraps a `Target` without being one, so it was unpacked. `playwright_locator()` now dispatches on `tuple`. `TestPlaywrightLocator::test_playwright_locator_with_smart_target` covers it. `gx_standing` found and diagnosed this.
- **Scope expansion.** `gx_standing` relayed John's answer to the scope question as yes to both items ("say yes to the first thing", by voice at 17:05 UTC, the first of its two questions being this one). I did not hear it from John directly.
  - `a6445b2c82d` is `9ba1f01da04` from `galaxy_ui_driver`: a collection upload returns one hid from `start_for_uploaded_hids`, and `test_upload_pair` asserts it. It stays in `start_for_uploaded_hids` rather than `_staged_dataset_count`, because the staged-item check must still count the files.
  - `500976102fa` adds "Using it outside the test suite" to `packages/selenium/README.rst`. Its example was run against this worktree's Galaxy under Playwright: it registered, uploaded pasted content, opened the dataset and wrote the screenshot.
- The re-scope steps in the workhorse process (an `_alt_original_scope` branch, a full re-harden) were not run for two additions this small. `397e9950a31` is the original scope but carries the regression, so it was not kept as an alt.

## What hardening changed

- **History** is now baseline tests, then five behavior-preserving refactors (the upload module move, its typing, the workflow helper moves, output rename through `rename_modal_rename`, `playwright_locator`), then eight feature commits. See [baseline_refactor.md](baseline_refactor.md).
- **Tests** ([test_challenges_debrief.md](test_challenges_debrief.md)):
  - `test_extract_rename_input` had no `@selenium_test`, `@managed_history` or `@skip_without_tool`; fixed.
  - Dropped the Mock-based `workflow_run_wait_for_ok` unit test.
  - Dropped the E2E `test_paste_content_from_standalone_context`. It built the context with `object.__new__`, so it only proved the class includes the mixin, which every upload test now proves.
  - The navigation and `build_url` unit tests were rewritten to use real constructors and a small hand-built component tree.
- **E2E polish** ([polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md)): `extract_workflow_toggle_job` and `extract_workflow_toggle_output_star` wait for the card to flip, and five sleeps left `test_workflow_extraction.py`.
- **Codex** ([codex_review.md](codex_review.md)): four fixes.
  - `resolve_component` works for label and text paths.
  - Uploaded hids are right for composite uploads.
  - The hid helpers refuse an upload aimed at another history.
  - The extraction rename helpers reuse `rename_modal_rename`.
- **Quality review** ([thermo_nuclear_review.md](thermo_nuclear_review.md)):
  - `UsesUploadActivity` is a real `NavigatesGalaxy` subclass, so the `TYPE_CHECKING` trick and the load-bearing base order are gone.
  - The moved module is typed, and its `mypy.ini` block is down to `warn_return_any = False`.
  - Dead code is removed, and the API docs point at the new module path.

## For the galaxy_ui_driver restack

Drop `9ba1f01da04` from the stack: it is now `a6445b2c82d` here, with the same change. The standing record's "Upload and history tests" group loses "collection upload counts".

Every name gxui uses keeps its name and signature. What differs:

- `extract_workflow_toggle_job` and `extract_workflow_toggle_output_star` block until the card shows the new state and time out if it never flips. gxui calls neither.
- `start_for_uploaded_hids` and `start_and_wait_for_uploaded_hids` raise after `select_target_history`. gxui's upload verb must not ask for hids when uploading to another history.
- `workflow_extract.input_rename_input` and `input_rename_confirm` are gone from `navigation.yml`; `extract_workflow_rename_input` uses `rename_modal_rename("input", …)`. gxui uses raw locators there, so nothing breaks.
- `galaxy.selenium.upload_activity_helpers.NavigatesGalaxyMixin` and `UsesUploadActivity._rule_import_context` are removed. gxui uses neither.
- `UsesUploadActivity` is a runtime subclass of `NavigatesGalaxy`. `test_user_activation.py` on the stack lists it after `SeleniumIntegrationTestCase`; that still works but is redundant.
- The no-staged-items `AssertionError` has a new message.
- Tests gxui may touch were rewritten or dropped: `test_navigation_components.py`, `test_context.py`, `test_ui_helpers.py`, `test_smart_components.py`, `test_upload_activity.py`. gxui's copy of `test_extract_rename_input` lacks the decorators too.
- `test/unit/test_selenium_test_context.py` now arrives in the baseline tests commit.

## Likely conflicts with #24137

A trial merge of the original head with #24137 conflicted in `lib/galaxy/selenium/cli.py`, `lib/galaxy/selenium/context.py` and `test/unit/selenium/test_context.py`. Hardening changed `context.py` (one base class, one import fewer) and `test_context.py` again, so those conflicts remain; `cli.py` and the package metadata were not touched further. Not resolved here. The new README section is a fresh section above "Building CLI Tools"; #24137 touches the package metadata, so check the README there too.

## Checks

On `500976102fa` unless noted:

- mypy as CI runs it (`cd lib && mypy . ../test`): no issues in 2761 files (run before the README commit, which changes no Python).
- `make format`: nothing to change.
- `test/unit/selenium` plus `test/unit/test_selenium_test_context.py`: 569 passed, 1 skipped, with `test_driver_factory.py` deselected (its 5 failures are this host's missing drivers).
- E2E under Playwright:
  - `test_run_apply_rules_tutorial`, `test_upload_pair`, `test_upload_list` and `test_upload_simplest` passed.
  - `test_paste_content`, `test_paste_content_converts_to_posix_lines_by_default`, `test_composite_file_upload`, `test_target_history_change`, the data library list upload and five `test_dataset.py` tests passed.
  - Two `test_dataset.py` tests failed in that run: `test_history_dataset_display_text` (timeout waiting on the display frame's body) and `test_history_dataset_auto_detect_datatype` (auto-detect gave `gg`, not `txt`). Neither goes through the code changed since `397e9950a31`, and `gx_standing` reported only the tutorial test failing in fork CI on that head. I did not run them on `dev` here, so treat them as unexplained until fork CI on the new head reports.
- Earlier, on `397e9950a31`: the workflow extraction tests, the Codex-fix tests and the upload tests listed in the earlier debrief passed; every commit collected and passed the fast unit files; the baseline tests pass on `dev` alone. The per-commit check was not repeated after the fold.

Not done:

- Fork CI has not reported on `500976102fa`.
- Nothing ran under the Selenium backend (no chromedriver here).
- The full E2E suite, `packages/test.sh` and the docs build were not run locally.
- The screenshots step was not run. The only client change is the `data-input-hid` attribute, with no visible effect.
- The performance challenge was skipped; nothing here touches queries, endpoints or polling.

## Follow-ups not taken

- About ten raw selectors and one sleep inside the moved upload module.
- The phantom hid after `UploadItem.remove` (no caller).
- Splitting the 1,085-line upload module and collapsing its `BaseUploadContext` wrapper layer.
- The pre-existing sleep in `navigate_to_workflow_extraction`.
- The `preferences.activity` → `activity_bar.more` rename stays with the Activity Bar tests, since `activity_bar.more` doesn't exist on `dev`.
