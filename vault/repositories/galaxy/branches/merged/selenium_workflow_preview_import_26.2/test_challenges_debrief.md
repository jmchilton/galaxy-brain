Run via Claude Fable 5.2 at default effort.

# Test challenges: selenium_workflow_preview_import_26.2

Challenged the four browser tests and the helper on the branch (head `0fcc89c5ecc`, base `origin/release_26.2`). All four stay unchanged. One test was added and left uncommitted: `test_preview_import_requires_login`, which checks that an anonymous visitor sees the preview's Import button disabled. It passes on release_26.2 code, so it belongs in the "Baseline tests" commit (with a one-line follow-up in the helper commit, described below). No test showed a bug in release_26.2.

## Not acted on

- **Owner sees Edit, not Import.** `WorkflowPublishedButtons.vue` swaps Import for Edit when the viewer owns the workflow, and no test checks it. The natural place is one assertion in `test_workflow_management.py::test_view`, but those lines are rewritten by the helper commit, so a baseline hunk there would conflict when folded in. A separate browser test costs more than the branch is worth. Say if you want it.
- **Proving a disabled Import click does nothing.** The new test asserts `aria-disabled` and the "Log in to…" title. Asserting that no tab opens means waiting out a timeout to prove a negative.
- **Exact name of the imported copy.** `_assert_one_new_copy` checks that the copy's name contains the public workflow's name. The two import routes name the copy differently, and the preview test already asserts the route's own message, which names the workflow.
- **A screenshot of the import message page.** `test_run_from_preview_and_import` already screenshots the preview; the legacy message page adds little.
- **Error paths of `/workflow/imp`** (imports disabled, deleted workflow). The preview never offers the button in those states, so these are controller behaviour, not this branch's UI scope.
- **Merging the two `run_form=true` TRS tests**, and dropping the `trs_version_id` assertion from the TRS URL path. Same reasoning as the earlier round, rechecked: the two go through different client code, and the assertion is one API call in a shared helper.
- **Rerunning the TRS tests.** Nothing under them changed in this run, and they need live dockstore.org.

<details>
<summary>Full detail</summary>

## Added

`lib/galaxy_test/selenium/test_published_workflows.py`, one hunk, uncommitted, for the "Baseline tests" commit (`f7f1179d41b`):

```python
    @selenium_test
    def test_preview_import_requires_login(self):
        # Anonymous users can read a public workflow's preview, but its Import button is disabled.
        self.workflow_preview_open(self.name_1, tab=self.navigation.workflows.published_tab)
        import_button = self.components.workflows.preview_import_button.wait_for_visible()
        assert import_button.get_attribute("aria-disabled") == "true"
        assert import_button.get_attribute("title") == "Log in to Import Workflow"
```

Why: `/workflow/imp` requires a login, and the preview is the one place an anonymous visitor meets the Import button. release_26.2 has no unit or browser test for `WorkflowPublishedButtons.vue`. The test fails if the button is enabled for anonymous users (no `aria-disabled`) or loses its login hint.

Folding it in takes two steps, because the working tree shows the test as it reads at the head. In the "Baseline tests" commit the first line of the body must be `self._open_preview_of_workflow_1()`, the local helper that commit's other two tests use. The helper commit (`0fcc89c5ecc`) then changes that line to the `workflow_preview_open(...)` call above, along with the other two.

## Challenge of each existing test

| Test | Verdict |
| --- | --- |
| `test_run_from_preview_and_import` | Keep. Drives preview Run link, run form and its import button, then checks the copy through the API. Records the user's workflow ids first, so a retry passes. |
| `test_import_from_preview` | Keep. Only test of the preview's Import button and of the legacy `/workflow/imp` route. The nearest existing coverage, `WorkflowDisplay.test.js`, checks only an `href` on a different component. It asserts the message in the new tab and the copy through the API. The route imports before it answers, so the count of new copies is settled when the message shows. `visit_new_window` closes the tab on failure, so a retry starts clean. |
| `test_auto_import_by_trs_url_run_form`, `test_auto_import_by_trs_id_run_form` | Keep. #24618 covers the redirect to the list and query parsing; nothing on release_26.2 checks that `run_form=true` reaches the run page, or that the version in an id launch link is the one imported. |
| `test_view` (uses the helper) | Keep. Same assertion as before through `workflow_preview_open`. |

## Other checks

- **Unit tests.** The branch adds none, so the unit-test challenges do not apply.
- **Helpers.** `workflow_preview_open` now has four callers. `_assert_one_new_copy` has two. Tests use `workflow_populator.index()`, `index_ids()` and `download_workflow()`; no raw HTTP.
- **Baseline rule.** The branch changes no application code, so every test is a baseline test and passes on release_26.2.
- **Shared state.** The new test relies on each test starting logged out. Confirmed by running it last in the class, after two tests that log in. Only the head form was run; the baseline form with `_open_preview_of_workflow_1()` was not run on its own.
- **Practices.** Selectors come from `navigation.yml`, waits are explicit, there are no sleeps, and setup goes through populators. The disabled check follows the existing `aria-disabled` pattern in `test_history_dataset_state.py` and `test_workflow_extraction.py`.

## Results

Playwright backend against the worktree's Galaxy on :8090, from WORKING_DIRECTORY, with the new test in the working tree:

```
database/tmp/e2e.sh run playwright "lib/galaxy_test/selenium/test_published_workflows.py::TestPublishedWorkflowsGrid::test_preview_import_requires_login" > database/tmp/tc_anon.log 2>&1 < /dev/null
database/tmp/e2e.sh run playwright "lib/galaxy_test/selenium/test_published_workflows.py" > database/tmp/tc_class.log 2>&1 < /dev/null
```

First: 1 passed in 21s. Second: 4 passed in 83s (`test_index`, `test_run_from_preview_and_import`, `test_import_from_preview`, `test_preview_import_requires_login`).

`ruff check` and `black --check` pass on the changed file. `mypy` on the file reports one more "untyped function" error, the same kind every test method in the file already gets when the file is checked alone.

Not run: the Selenium backend (no Chrome on this host), `test/integration_selenium/test_trs_import.py`, and `test_workflow_management.py::test_view`.

</details>

Coordinator note: the new test is in the "Baseline tests" commit (`d4b6904c585`), with its `workflow_preview_open` form in `d7af0650dd1`. The baseline form was run on its own and passes.
