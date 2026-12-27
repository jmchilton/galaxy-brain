# selenium_standalone_package: hardening debrief

**STATUS: BLOCKED on a scope decision.** Hardening is done and the branch is pushed, but the scope evaluation recommends a modest expansion, so polish was not started.

Head `397e9950a31` on `jmchilton`, 14 commits on `dev` `7a37cb6d63d`, 62 files, +463/−261. The starting head `fd70665756a` is kept on `jmchilton` as `selenium_standalone_package_backup_2026_12_27`.

```
created .../differential-review/snapshots/20261227T130833Z-hardening-397e9950a314.json
  hardening @ 397e9950a314 vs origin/dev (merge-base 7a37cb6d63d3)
  first snapshot: 14 commits, 62 files, 140 hunks
```

## Decision for John

[The scope evaluation](scope_evaluation.md) recommends adding two things and removing nothing:

1. **The collection-upload hid fix from the stack.** `9ba1f01da04` on `galaxy_ui_driver` ("Count a collection upload as one new history item") is three lines in `start_for_uploaded_hids` plus `test_upload_pair`. This branch makes that helper public and already fixed its composite and other-history cases, so the collection case belongs with them. The evaluation suggests putting it in `_staged_dataset_count`.
2. **A "Using it outside the test suite" section in `packages/selenium/README.rst`**: build a `GalaxySeleniumContextImpl`, upload through `upload_context`, resolve a navigation path. The only test that showed standalone use was dropped (below), so the PR has no worked example of its own pitch.

If you accept: both are small, need one E2E run (`test_upload_pair`) and a re-check of the README against #24137 and gxui, and then polish can start. `galaxy_ui_driver` drops `9ba1f01da04` on restack and the standing record's "Upload and history tests" group loses "collection upload counts".

If you decline: the branch is ready for polish as it stands.

The evaluation also lays out four ways to split the PR (it recommends none). The most useful is probably peeling `galaxy_url` off first, which confines the `cli.py` conflict with #24137 to a tiny PR.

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

A trial merge of the original head with #24137 conflicted in `lib/galaxy/selenium/cli.py`, `lib/galaxy/selenium/context.py` and `test/unit/selenium/test_context.py`. Hardening changed `context.py` (one base class, one import fewer) and `test_context.py` again, so those conflicts remain; `cli.py` and the package metadata were not touched further. Not resolved here.

## Checks

- mypy as CI runs it (`cd lib && mypy . ../test`): no issues in 2761 files.
- `make format`: nothing to change.
- `test/unit/selenium` plus `test/unit/test_selenium_test_context.py`: 568 passed, 1 skipped, with `test_driver_factory.py` deselected (its 5 failures are this host's missing drivers).
- E2E under Playwright, in separate serial runs, all passing:
  - six workflow extraction tests after the toggle change;
  - `test_composite_file_upload`, `test_target_history_change`, `test_extract_rename_input`, the output star/label test and the cancel-rename test after the Codex fixes;
  - `test_paste_content`, `test_deferred_upload`, `test_composite_file_upload` and `test_target_history_change` after the mixin change.
- Every commit collects and passes the fast unit files; the baseline tests pass on `dev` alone.

Not done:

- Fork CI has not run on `397e9950a31`; the last green run was on the starting head.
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
