Refactor ahead of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver) - let a plain script drive Galaxy's UI with the helpers the E2E tests use.

Galaxy's E2E tests hold the most complete description we have of how to operate the UI: about 4,000 lines of `NavigatesGalaxy` methods and every selector in `navigation.yml`. The `galaxy-selenium` package publishes that, but on `dev` a script that installs it can't upload a file. The Upload Activity helpers live in `galaxy_test`, and so do the workflow extraction helpers, so using them means importing the test framework, pytest included. With this change the package is enough:

```python
from galaxy.selenium.context import GalaxySeleniumContextImpl

gx = GalaxySeleniumContextImpl(
    {
        "local_galaxy_url": "http://localhost:8080",
        "driver": {"backend_type": "playwright", "headless": True},
    }
)
try:
    gx.register()  # a throwaway account; gx.submit_login(email, password) for a real one
    uploader = gx.upload_context("paste-content")
    uploader.stage_paste_content("chr1\t10\t20\n")
    hids = uploader.start_and_wait_for_uploaded_hids()
    gx.history_panel_click_item_title(hids[0], wait=True)
    gx.save_screenshot("uploaded.png")
finally:
    gx.quit()
```

This is the example in the new "Using it outside the test suite" section of `packages/selenium/README.rst`. It was run as written against a local Galaxy under Playwright.

***gxui, the CLI that motivated this, is not in this PR. Nothing here adds a command or a dependency.***

Test authors get something too. Every `SeleniumTestCase` can now upload, so about 40 test classes drop a mixin:

```diff
-from .upload_activity_helpers import UsesUploadActivity
-
-class TestUploads(SeleniumTestCase, UsesHistoryItemAssertions, UsesUploadActivity):
+class TestUploads(SeleniumTestCase, UsesHistoryItemAssertions):
```

***Most of the 63 files are that two-line import change. Git shows the upload module, about 1,100 lines, as a rename, and the rest of the diff is about 500 lines.***

***Existing tests check what they did before, plus three new assertions on the hids the upload helper returns.*** Those are in `test_upload_pair`, `test_composite_file_upload` and `test_target_history_change`. One E2E test is new, `test_extract_rename_input`.

## What changed

| Area | Change |
| --- | --- |
| Upload Activity helpers | Moved to `galaxy.selenium.upload_activity_helpers` and typed. Every `GalaxySeleniumContext` includes them. |
| Uploaded hids | `start_for_uploaded_hids()` and `start_and_wait_for_uploaded_hids()` are public and return one hid for a collection or composite upload. |
| Workflow extraction | The step helpers and `workflow_run_wait_for_ok` move into `NavigatesGalaxy`. The toggle helpers wait for the card to change, which removes five sleeps from the tests. |
| Extraction input rename | New `extract_workflow_rename_input`, with a `data-input-hid` attribute on the input card and an E2E test. This is the only client change. |
| Navigation paths | `components.resolve_component("history_panel.item(hid=3).title")` returns a Target that can wait and click. Label and text paths resolve too. |
| Playwright | `playwright_locator(target)` gives a Playwright `Locator` for a component, and replaces eight hand-built lookups. |
| URLs | A Galaxy served under a path prefix keeps the prefix. |
| Docs | The README section above, one-line docstrings on ten `NavigatesGalaxy` methods, and `writing_tests.md`. |

The commits are ordered for reading one at a time: baseline tests that pass on `dev`, then five refactors (the two moves, typing, two extractions), then one commit per addition or fix. The refactors change no behavior the tests rely on; the Playwright one also lets `find_element` and the two select helpers take a wrapped component.

<details><summary>Bugs fixed on the way</summary>

- `resolve_component_locator("tool_form.generate_tour")` and other paths ending at a label or text raised `AttributeError`.
- A context for a Galaxy at `https://example.org/galaxy` (no trailing slash) built `https://example.org/api/...`, dropping the prefix. This affected the Jupyter context and `dump_tour`.
- The uploaded-hid helper returned one hid per file for a collection upload, so it waited on a hidden element instead of the collection. For a composite upload it raised "No staged upload items found". The helper was private on `dev`.
- `extract_workflow_toggle_output_star` slept instead of waiting, and callers of `extract_workflow_toggle_job` slept after it.

</details>

<details><summary>What moved, for anyone with a branch that imports it</summary>

- `galaxy_test.selenium.upload_activity_helpers` is now `galaxy.selenium.upload_activity_helpers`. There is no alias at the old path. A test class that lists `UsesUploadActivity` after `SeleniumTestCase` keeps working once the import is updated, but no longer needs it. Listed before `SeleniumTestCase` it is now a `TypeError` (no consistent MRO), so drop it.
- `extract_workflow_toggle_job`, `extract_workflow_toggle_output_star`, `extract_workflow_rename_output` and `extract_workflow_cancel_rename_output` moved from `ExtractsWorkflows` to `NavigatesGalaxy`, and `workflow_run_wait_for_ok` from `RunsWorkflows`. Names and signatures are the same.
- The two toggle helpers now block until the card shows the new state, and time out if it never does.
- `start_for_uploaded_hids()` raises an `AssertionError` after `select_target_history()`, because it predicts hids from the current history.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- `galaxy-selenium` is a published package, so the new public names (`upload_context` on every context, `start_for_uploaded_hids`, `start_and_wait_for_uploaded_hids`, `extract_workflow_rename_input`, `playwright_locator`, `resolve_component`, `sub_components`, `galaxy_url`) become something outside callers may depend on. All are small and additive.
- The old import path `galaxy_test.selenium.upload_activity_helpers` is gone without an alias. Open PRs that add upload tests will need a one-line fix: drop the mixin, or update its import.
- The client change is one `data-` attribute on workflow extraction input cards.
- 🔀 #24137 conflicts with this in `lib/galaxy/selenium/cli.py`, `context.py`, `test/unit/selenium/test_context.py` and `test_has_driver.py`. Whichever merges second needs a rebase.

</details>

<details><summary>Risk Review Advice</summary>

The part to look at is whether these helpers belong in the published package at all, and whether `GalaxySeleniumContext` should include the upload helpers by inheritance. The upload module itself is moved as it was, apart from type annotations; its remaining raw selectors and its size are left for a follow-up so the move stays a rename.

</details>

## Context

Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), used by gxui, a CLI on that branch that drives a live Galaxy through these same helpers; gxui itself is not in this PR. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? Test and script authors get an exception that names the problem, except that a bad component path reports only the missing segment.
  <details>

  - **Uploaded hids after `select_target_history`:** `AssertionError: Uploaded hids are only known for uploads into the current history.` It is raised before the upload starts, so nothing is half done.
  - **Uploaded hids with nothing staged:** `AssertionError: No staged upload items found. Stage files or content before starting the upload.` This is also raised before the upload starts. A composite upload with no slots filled skips this check and times out waiting for the Start button to be enabled.
  - **An uploaded dataset that never becomes ok:** the existing history panel timeout, `Failed waiting on history item 6 state to change to [ok] current state [error].`
  - **An extraction checkbox or star that doesn't flip:** `TimeoutAssertionError: Timed out after … seconds waiting on extraction card checkbox for job <id> to toggle.` The default wait is 5 seconds. These helpers used to return without checking.
  - **`resolve_component` on a bad path:** `AttributeError: Failed to find referenced sub-component/selector/label/text [nope]`, or `Could not find child [nope] in {…}` below a selector. A path that continues past a label or text raises `KeyError: … has no child [title]`. None of them gives the full path.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes.
  <details>

  - `resolve_component`, `resolve_component_locator` and `sub_components` are checked on real component trees, with the expected selectors written out for each path.
  - `build_url` is checked on contexts built through their constructor, with only the browser launch stubbed.
  - `playwright_locator` and `SmartComponent.resolve_component` run in a real browser against fixture pages.
  - The "no test framework" check imports the modules in a fresh interpreter that refuses `galaxy_test` and `pytest`.
  - The uploaded hids have no unit tests. Browser tests assert them for a composite and a paired collection upload, and assert the error after `select_target_history`.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes.
  <details>

  The first commit, `62ca0f59568`, only touches three files under `test/unit`. Its seven new tests pass on an export of that commit, whose library code is the same as that of the `dev` commit it branches from.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_standalone_package/pr_checklist/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep everything and add two small pieces: the collection-upload hid fix and the README section.</summary>

Both additions are in. The evaluation found the public hid helper wrong for collection uploads, and nothing in the PR that showed the package used on its own. Considered and left out: cleaning up or splitting the moved upload module (it would stop Git showing the move as a rename), a new context constructor, moving the smaller API additions to the gxui PR, and splitting the extraction input rename into its own PR. The report also lists four ways to split this PR if reviewers want one.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_standalone_package/scope_evaluation/). Run via claude-fable-5-2 at default effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Eight findings, all fixed; eleven more left as follow-ups in the moved upload module.</summary>

- `UsesUploadActivity` is a real `NavigatesGalaxy` subclass, replacing a `TYPE_CHECKING` mixin whose base order mattered.
- The moved module is typed, and its `mypy.ini` block is down to `warn_return_any = False`.
- Dead code that would have become public API is removed.
- All eight Target lookups in the Playwright driver use `playwright_locator`, and `resolve_component_locator` is written once.
- The API docs point at the new module path.

Left for later: about ten raw selectors and one sleep in the upload module, its size, and its wrapper layer.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_standalone_package/thermo_nuclear_review/). Run via claude-fable-5-2 at default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>One real test bug fixed, two tests that only restated the implementation dropped, the rest tightened.</summary>

- `test_extract_rename_input` had no `@selenium_test`, `@managed_history` or `@skip_without_tool`, so it ran in the user's default history with no failure screenshot. Fixed.
- Dropped a Mock-based test of `workflow_run_wait_for_ok` and an E2E test that built its context with `object.__new__`.
- The `build_url` and navigation path tests now use real constructors and a small hand-built component tree.
- Tests that pin behavior `dev` already has moved to a leading baseline commit.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_standalone_package/test_challenges_debrief/). Run via claude-fable-5-2 at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Six findings: four fixed, one already fixed, one left as a follow-up.</summary>

- `resolve_component` raised `AttributeError` for label and text paths. Fixed, with a unit test.
- Uploaded hids were wrong after `select_target_history`. The helper now refuses, and an E2E test asserts it.
- Uploaded hids always raised for composite uploads. Fixed; `test_composite_file_upload` asserts the hid.
- The extraction rename helpers repeated `rename_modal_rename`. They now call it.
- Left: a phantom hid after `UploadItem.remove`, which has no caller.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_standalone_package/codex_review/). Run via gpt-6.3-astra.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>History reordered into baseline tests, five refactors, then the additions and fixes, with the same final tree.</summary>

The first commit adds only tests, and they pass on `dev`. The next five move the upload module, type it, move the workflow helpers, reuse `rename_modal_rename` for output renames, and extract `playwright_locator`. Every commit after that adds one thing or fixes one thing.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_standalone_package/baseline_refactor/). Run via claude-fable-5-2 at default effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] This is a refactoring of components with existing test coverage.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
