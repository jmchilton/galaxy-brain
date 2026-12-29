Run via claude-fable-5-2 at default effort.

# Thermo-nuclear code quality review: selenium_standalone_package

The review raised eight findings that hold up and I fixed all eight in place; eleven more were considered and left, mostly as follow-ups in the moved upload module. `UsesUploadActivity` is now a real `NavigatesGalaxy` subclass, the moved module is typed and loses all but one of its mypy relaxations, and the review turned up a stale API-doc entry for the old module path.

Six local commits sit on top of `6a3bfabd5fb`. Nothing was pushed and history was not rewritten.

| Commit | Change |
| --- | --- |
| `4fcb933802a` Make UsesUploadActivity a NavigatesGalaxy subclass | The `TYPE_CHECKING` mixin trick leaves `galaxy.selenium`; `GalaxySeleniumContext(UsesUploadActivity)` has one base. |
| `fad295253e9` Keep the upload target-history flag with the rest of the staging state | `_targets_current_history` moves from the wrapper to `UploadContext`. |
| `db6e3bc8c94` Type the Upload Activity helpers and drop most of their mypy relaxations | 17 annotations; `mypy.ini` block reduced to `warn_return_any = False`; dead code removed. |
| `ed6d3df022d` fixup! Resolve navigation paths that end at a label or text | One `resolve_component_locator` on `Target`. |
| `1040bca8583` fixup! Expose Playwright locators, upload hids and sub-components publicly | The other five Target lookups use `playwright_locator`. |
| `199538a3609` fixup! Lift reusable upload and workflow UI helpers into galaxy.selenium | API-doc entry moved to `galaxy.selenium.rst`. |

The first three are new commits, not fixups. The class change has to land with or after the tip commit (before it, `TestDataset(UsesUploadActivity, SeleniumTestCase)` still exists and would be an MRO error), and all three touch neighbouring lines of one file, so fixups into different commits would conflict on autosquash. When history is restructured, `4fcb933802a` belongs in "Give every Galaxy UI context the Upload Activity helpers" and the other two in "Lift reusable upload and workflow UI helpers".

`context.py` changed again (one import and the class bases), so the conflict with #24137 there is slightly different. `cli.py` and the package metadata are untouched by this step.

## Not acted on

- **`upload_activity_helpers.py` is 1,085 lines.** It was 1,082 on `dev`, so this branch does not push it over 1,000. It holds six things (items, staging, the panel context, the inline context, the zip and rule wizards, and the per-method wrappers) and should be split, but that is a follow-up to a move, not part of it.
- **The wrapper layer in that module.** `BaseUploadContext` and its seven subclasses only forward to `UploadContext`, and `upload_context` needs a `# type: ignore[return-value]` to pick one. Per-method subclasses of `UploadContext` would delete the layer. It predates the branch and needs the whole upload suite run under both backends.
- **`navigates_galaxy.py` grows from 4,159 to 4,240 lines.** The moved extraction helpers join the `extract_workflow_*` helpers that already live there. Splitting `NavigatesGalaxy` by feature is its own project; `UsesUploadActivity` as a subclass now shows what that looks like.
- **`_staged_dataset_count`.** Holds up. The override sits on `CompositeFileContext`, the one class that knows a composite upload makes one dataset. The alternative is another `_current_method_id == "composite-file"` check in `UploadContext`.
- **`galaxy_url` in `navigates_galaxy.py`.** Holds up. It sits beside the abstract `build_url` and both implementations call it. `galaxy.util` has no equivalent, and adding one there would put an API in another package for two callers.
- **The two toggle helpers share a record, click, wait-for-flip shape.** Two uses of six lines; a helper taking a state callback would not be clearer.
- **`assert_label_within_its_column` is a test assertion on a library class.** `NavigatesGalaxy` already has nine `assert_*` methods, so it is in keeping. Two test modules use it.
- **`ExtractsWorkflows` keeps some helpers.** What stays needs the populators or only counts cards for assertions. The split is right.
- **Raw selectors and one sleep in the moved module.** Already listed as a follow-up in the E2E polish debrief.
- **A removed staged item leaves a phantom hid.** Still open from the Codex review.
- **`test/unit/test_selenium_test_context.py` sits loose in `test/unit/`.** #24137 adds the suite it should move into.

## Claims checked

- **"The other mixin order made mypy report ~1700 errors."** Not reproduced. It is moot now: `GalaxySeleniumContext` has one base, so there is no order to get wrong. The record's sentence about `UsesUploadActivity` coming first in the bases should go.
- **mypy baseline.** The brief says `dev` reports 23 errors from `cd lib && mypy . ../test`. This run reported none (see Checks). I did not run `dev` to explain the difference.

## Packaging

No change needed.

- `packages/selenium/src/galaxy/selenium` is a symlink to `lib/galaxy/selenium`, so the moved module ships in `galaxy-selenium` with no manifest edit. It imports only `navigates_galaxy`, `smart_components` and `web_element_protocol`, so no new dependency.
- `packages/test_selenium` already depends on `galaxy-selenium`, which is where its tests now get the helpers.
- `packages/selenium/tests/seleniumtests` is a symlink to `test/unit/selenium`, so the new unit tests run in the package suite. `test_ui_helpers.py` passes there in principle: it resolves the import root from `galaxy.selenium.__file__`. I did not run `packages/test.sh`.
- `packages/selenium/mypy.ini` is a symlink to the root file, so the package's own mypy run sees the reduced relaxation.
- The package's pytest runs `--doctest-modules`; the moved module's docstring examples have no `>>>` prompts, so nothing is collected from it.

## API changes affecting galaxy_ui_driver

- `UsesUploadActivity` is a subclass of `NavigatesGalaxy` at runtime, not a plain mixin. `GxuiContext(GalaxySeleniumContextImpl)` is unaffected. `test/integration_selenium/test_user_activation.py` on `galaxy_ui_driver` still lists `UsesUploadActivity` after `SeleniumIntegrationTestCase`; that keeps working but is redundant and can be dropped on restack. Listing it before a context class is an MRO error, as it already was on this branch.
- `galaxy.selenium.upload_activity_helpers.NavigatesGalaxyMixin` is gone. `galaxy_ui_driver` does not import it. `galaxy_test.selenium.framework.NavigatesGalaxyMixin` is unchanged.
- `UsesUploadActivity._rule_import_context` is removed. Nothing called it, on either branch.
- `Target.resolve_component_locator` now exists on every Target, labels and text included. Additive.
- The no-staged-items `AssertionError` from `start_for_uploaded_hids` has a new message.
- Unchanged: `playwright_locator`, `start_for_uploaded_hids`, `start_and_wait_for_uploaded_hids`, `sub_components`, both `resolve_component` methods, `galaxy_url`, `workflow_run_wait_for_ok`, the `extract_workflow_*` helpers and the `workflow_extract.input_*` selectors.

## Checks

- E2E under Playwright, against this worktree's own Galaxy (8090) and Vite (5180), one serial run, both stopped afterwards: `test_upload_activity.py::TestUploadActivity::` `test_paste_content`, `test_deferred_upload`, `test_composite_file_upload` and `test_target_history_change`, 4 passed in 137 s. They cover the class change, the removed `set_deferred` branch, the hid helpers and the moved target-history flag. The run waited about 35 minutes for another session's browser to finish.

- Unit: `PYTHONPATH=lib pytest -p no:postgresql -q test/unit/selenium test/unit/test_selenium_test_context.py --deselect test/unit/selenium/test_driver_factory.py`: 568 passed, 1 skipped. `test_driver_factory.py` on its own: 15 passed, 5 failed, the known host failures (no chromedriver, geckodriver or Firefox libraries).
- mypy as CI runs it, `cd lib && ../.venv/bin/mypy . ../test`: "Success: no issues found in 2761 source files".
- Before the typing commit, the same module with its `mypy.ini` block removed gave 17 errors; with the annotations and only `warn_return_any = False` it gives none.
- Every module in `lib/galaxy_test/selenium` and `test/integration_selenium` imports (120 modules). `GalaxySeleniumContextImpl`'s MRO is `GalaxySeleniumContext`, `UsesUploadActivity`, `NavigatesGalaxy`, `HasDriverProxy`.
- `ruff check`, `black --check` and `isort --check` are clean on the four touched Python files.
- Not run: the docs build, `packages/test.sh`, the Selenium backend.

<details>
<summary>Full review</summary>

Scope: `git diff -M origin/dev...HEAD` at `6a3bfabd5fb`, 60 files, +438/−202. Findings are in the prompt's priority order. The size of the upload-helper move was not counted against the branch.

**1. Structural: `UsesUploadActivity` is one class to mypy and another at runtime.** Fixed.
`upload_activity_helpers.py` copied `framework.py`'s trick: `NavigatesGalaxyMixin` is `NavigatesGalaxy` under `TYPE_CHECKING` and `object` otherwise. In the test framework that buys something, because those mixins are added to test classes next to `SeleniumTestCase`. Here it does not: after the tip commit `GalaxySeleniumContext` is the only class that includes `UsesUploadActivity`. The cost was real. `GalaxySeleniumContext(UsesUploadActivity, NavigatesGalaxy)` had a base order that only one of its two MROs required, a comment explaining the trick in a public module, and a second definition of `NavigatesGalaxyMixin` to keep in step with the first. Making it `class UsesUploadActivity(NavigatesGalaxy)` deletes all three. I considered putting `upload_context` and `upload_inline` on `NavigatesGalaxy` itself; that is the most direct shape, but it adds eight overloads and an import cycle to a 4,200-line file, and the subclass is the decomposition that file needs more of.

**2. Type boundary: a new `galaxy.selenium` module arrived with every strict check off.** Fixed.
`mypy.ini` says new code must be fully typed and relaxes only modules that predate the rule. The moved module was exempt as test code, and the branch added a block switching off four checks "to preserve their typing baseline". Seventeen missing annotations were all it took to drop three of the four. `warn_return_any` stays off, as it is for `context`, `navigates_galaxy` and the other modules that read the untyped component tree. The entry moved into the alphabetical `galaxy.selenium` run.

**3. Dead and unreachable code became public API.** Fixed.
- `UsesUploadActivity._rule_import_context` cached a context on `_active_rule_import_context`; nothing calls it.
- `UploadItem.set_deferred` handled a `None` checkbox. Neither `_row_deferred_checkbox` returns `None`: one returns an element, the other raises. Typing the method made mypy's `warn_unreachable` agree.
- `UploadContext._select_method` was a copy of the method it inherits.

**4. State on a stateless wrapper.** Fixed.
`BaseUploadContext` forwards every call to `UploadContext`, which holds the staging state. The Codex-review fix put `_targets_current_history` on the wrapper, so the flag and the action that changes it lived in different objects. It now sits with `_item_count` and `_collection_config`.

**5. The new canonical helper was adopted at three of eight sites.** Fixed.
`playwright_locator` replaced the Target-or-tuple dispatch in `find_element` and the two `select_*` methods. `assert_absent_or_hidden`, `assert_disabled`, `is_displayed`, `find_elements` and `click` still built the selector and called `_frame_or_page.locator` by hand. All use the helper now. The `_wait_on_condition_*` methods need the selector string for `wait_for_selector`, so they stay.

**6. `resolve_component_locator` written twice, missing twice.** Fixed.
`SelectorTemplate` and `Component` each had the same one-line body, and `Label` and `Text` had `resolve_component` but no locator form. One default on `Target` covers all three Target classes. `Component` is not a Target and keeps its own.

**7. Stale API docs.** Fixed.
`doc/source/lib/galaxy_test.selenium.rst` still had an `automodule` for `galaxy_test.selenium.upload_activity_helpers`, which no longer exists, and `galaxy.selenium.rst` had no entry for the new path.

**8. Error text.** Fixed.
`start_for_uploaded_hids` told callers to stage "before creating collections", a leftover from the private helper's one use.

**Considered and left.** Items 9 to 19 are the "Not acted on" list above, plus the `arguments()` parser nested in `Component.resolve_component`, which predates the branch and is only reindented by it.

**Approval bar.** With the eight fixes, the diff has no structural regression of its own, no file crosses 1,000 lines because of it, and no cast, wrapper or optional parameter is added. The remaining debt is in the moved file and was there on `dev`.

</details>
