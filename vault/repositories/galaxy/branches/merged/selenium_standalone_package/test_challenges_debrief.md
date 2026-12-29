Run via claude-fable-5-2 at default effort.

# Test challenges: selenium_standalone_package

Not blocked. Seven local commits sit on top of `fd70665756a`: one "Baseline tests" commit and six fixups. Nothing was pushed and history was not rewritten.

## What changed

| Commit | Change |
| --- | --- |
| `b21099ac254` Baseline tests for navigation path locators and context URLs | New tests that pin existing behavior (see "Baseline or not"). Purely additive. |
| `b2131f53c13` fixup! Expose Playwright locators, upload hids and sub-components publicly | Two `sub_components` tests merged into one. |
| `8da24724c43` fixup! Resolve navigation paths to Targets, not just locators | `resolve_component` tests rewritten; the `SmartComponent` one moved to `test_smart_components.py` and runs against real drivers. |
| `0f044437259` fixup! Lift reusable upload and workflow UI helpers into galaxy.selenium | Mock-based `workflow_run_wait_for_ok` test dropped. |
| `27bdee08eec` fixup! Keep a Galaxy's path prefix when building its URLs | `build_url` prefix test now goes through the real constructor. |
| `60538d1ff68` fixup! Give every Galaxy UI context the Upload Activity helpers | E2E `test_paste_content_from_standalone_context` dropped. |
| `f866d6c4e30` fixup! Move workflow extraction step helpers into NavigatesGalaxy | `test_extract_rename_input` gets its missing decorators. |

No library code changed, so nothing in `lib/galaxy/selenium/context.py`, `cli.py` or the package metadata moved relative to #24137.

## Findings by test

**`test_extract_rename_input` had no decorators (real bug).** It was defined bare, without `@skip_without_tool("cat1")`, `@selenium_test` or `@managed_history`, unlike every other test in the class. It ran in the user's default history, with no failure screenshots or debug dump and no retry. The same omission is in `galaxy_ui_driver`'s copy. Added all three. The test body is otherwise fine: populators for setup, the new helper for the UI step, and an API assertion on the saved workflow.

**`test_workflow_wait_is_available_to_standalone_navigation`: dropped.** It asserted `Mock` call sequences on a four-line method that was moved verbatim, so it tested the implementation. The workflow-run E2E tests already call `workflow_run_wait_for_ok` (for example `test_workflow_run.py::test_execution_with_multiple_inputs`).

**`test_paste_content_from_standalone_context` (E2E): dropped.** It built a `GalaxySeleniumContextImpl` with `object.__new__` and copied three attributes onto it, so it skipped the constructor and proved only that the class includes `UsesUploadActivity`. Every upload test already proves that, because the tip commit removed the mixin from the test classes: `SeleniumTestCase` now gets `upload_context` only through `GalaxySeleniumContext`. Take the mixin off `GalaxySeleniumContext` and `test_paste_content` fails with the same `AttributeError`. The "no test framework needed" half is covered by the import check in `test_ui_helpers.py`.

I considered giving `GalaxySeleniumContextImpl` a way to accept an existing `ConfiguredDriver`. I did not: the only caller would be this test, gxui builds its context from a dict, and it would add a conflict with #24137 in `context.py`.

**`test_build_url_keeps_a_galaxy_path_prefix`: rewritten.** It used `object.__new__`, and set `url` and `target_url_from_selenium` to the same value, so `for_selenium` was not really tested. It now builds the context through its constructor with only the browser launch stubbed, the convention `test_jupyter_init_from_config` already uses in that file. It is parametrized over the base with and without a trailing slash. I did not add a separate test of the pure `galaxy_url` function: it would repeat the same cases, and would fail on `dev` at import, not at an assertion. `cli.py`'s `DriverWrapper.build_url` calls the same function and has no test of its own; it had none before.

**`test_navigation_components.py`: tightened.**
- `test_selectors_and_labels_are_public` asserted nothing about labels, and its first assertion passed on `dev`. Folded into one test: `sub_components` holds child components and not selectors.
- `resolve_component(...) is not None` was a silly assertion. It now checks identity: no path gives the base selector, and a parametrized selector gives itself.
- The `resolve_component` tests use a small hand-built `Component` tree, so they stop depending on what `navigation.yml` happens to contain.
- The `SmartComponent.resolve_component` test passed `Mock()` as the driver and checked only a selector string. It now lives in `test_smart_components.py`, uses that file's real Selenium and Playwright fixtures, and waits for the resolved button on the fixture page.

**`test_ui_helpers_import_without_test_framework`: kept.** A subprocess import check is the direct way to state the branch's point, and it is cheap. The two parameters overlap now that `context` imports `upload_activity_helpers`, but each is a public entry point, so both stay.

**`TestPlaywrightLocator`: kept.** Real browser, real fixture page, both input forms.

**`test/unit/test_selenium_test_context.py`: kept.** One correction to the record: commit `34a82badaef` does not move anything out of the package suite. `test/unit/selenium/test_context.py` is unchanged by it. It only adds a test of `galaxy_test.selenium.jupyter_context.init`, which nothing else imports, so it is the one place a broken MRO on `JupyterTestContextImpl` would show up outside mypy. The commit subject overstates it.

## Baseline or not

Pass on `dev` (belong in a leading "Baseline tests" commit):
- `b21099ac254`: `test_resolve_component_locator_follows_tour_paths`, `test_resolve_component_locator_without_path_is_the_base_selector`, `test_build_url_uses_the_browser_or_local_base`. Checked by running them with `dev`'s `components.py`, `context.py` and `navigates_galaxy.py` checked out: all pass. `resolve_component_locator` had no unit test and this branch rewrites it.
- `test_jupyter_test_init_from_config` in `test/unit/test_selenium_test_context.py` (commit `34a82badaef`), which passed in the same run.
- `test_ui_helpers_import_without_test_framework[galaxy.selenium.context]` passes on `dev` too, but it shares a parametrized test with the case below, so I would leave it where it is.

Fail without the branch at their own assertion:
- `test_build_url_keeps_a_galaxy_path_prefix[https://example.org/galaxy]`: verified against `dev`'s `context.py`; the URL loses `/galaxy`. The trailing-slash case passes on `dev`; it is there to show the two spellings agree.
- `test_ui_helpers_import_without_test_framework[galaxy.selenium.upload_activity_helpers]`: the subprocess exits non-zero.

Fail without the branch because the API is new (unavoidable for an added method):
- `test_sub_components_holds_child_components_only`, both `resolve_component` tests, `TestSmartComponentWrapping::test_resolve_component_wraps_path_target`, both `TestPlaywrightLocator` tests.
- E2E `test_extract_rename_input`: needs the new helper, the new `workflow_extract.input_*` selectors and the `data-input-hid` attribute.

Reordering note: `b21099ac254` appends to `test_navigation_components.py`, a file commit `b8e353d135e` creates. Moved to the front it has to create the file (docstring, imports, `TREE` and the two locator tests), and the later commits then add their tests around it. `8da24724c43` also moves `TREE` above the `resolve_component` tests, so expect a small conflict there.

## Test results

Unit, from the worktree root with `source .venv/bin/activate`:

- `PYTHONPATH=lib pytest -p no:postgresql -q test/unit/selenium/test_ui_helpers.py test/unit/selenium/test_context.py test/unit/selenium/test_navigation_components.py test/unit/selenium/test_smart_components.py test/unit/test_selenium_test_context.py "test/unit/selenium/test_has_driver.py::TestPlaywrightLocator"`: 78 passed.
- `PYTHONPATH=lib pytest -p no:postgresql -q test/unit/selenium test/unit/test_selenium_test_context.py`: 582 passed, 1 skipped, 5 failed. The five are the known `test_driver_factory.py` failures on this host (no chromedriver, geckodriver or Firefox libraries).
- `ruff check`, `black --check` and `isort --check` on the touched files: clean.
- mypy as CI runs it was not rerun here; only test files changed.

E2E under Playwright, against this worktree's own Galaxy and Vite (ports 8090 and 5180, both stopped afterwards):

- `pytest -p no:asyncio -p no:postgresql "lib/galaxy_test/selenium/test_workflow_extraction.py::TestWorkflowExtractionSelenium::test_extract_rename_input"`: passed twice (94 s and 84 s).
- The first attempt, straight after Vite started, ended in a setup ERROR after 37 s. I did not capture its traceback. It did not recur, and it matches the cold-Vite setup timeouts the E2E skill warns about, but that cause is an inference.
- Not run under the Selenium backend; this host has no chromedriver.
- `test_upload_activity.py` only lost a test, so it was not rerun.

## API changes affecting galaxy_ui_driver

None. No public name, signature or behavior changed.

Two things for the restack:
- `galaxy_ui_driver`'s copy of `test_extract_rename_input` also lacks its decorators; it will pick up the fix from this branch.
- If `galaxy_ui_driver` touches `test_navigation_components.py`, `test_context.py`, `test_ui_helpers.py` or `test_upload_activity.py`, expect conflicts with the rewritten and dropped tests.

## Not acted on

- `galaxy_url("https://host/galaxy", "/api")` drops the prefix, as `urljoin` does for an absolute path. No caller in `lib` or `test` passes a leading slash to `build_url`, so I left the behavior and did not pin it. Worth a line in the docstring if the reviewer cares.
- The Mock stub for the browser launch in `test_context.py` stays. It is the file's existing convention and the alternative is a real browser for a URL-joining test.
