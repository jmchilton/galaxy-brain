Run via Claude Fable 5.2 at default effort.

The review of the rebased diff (about 80 lines of tests and test helpers, head `6233b0f829c`) found no structural regression and one duplication worth fixing. It was fixed in `1fcb2e2a39b`; six smaller points were considered and left.

Acted on:

- **Two spellings of "which workflows are new" (finding 1).** The public workflow test snapshotted ids with `workflow_populator.index_ids()`, while `_import_workflow_to_run_form` rebuilt the same list with comprehensions over `index()`. The TRS helper now uses `index_ids()` for both the snapshot and the comparison.

Not acted on:

- **`tab: Target | None` on `_workflow_card_action` (finding 2).** It is one branch with a natural default (My workflows). The alternatives, passing an opener callable or moving the parameter to `workflow_index_open`, carry the same option in a less direct form.
- **`preview_run_button` matches on `href` (finding 3).** A `data-description` hook on the button would be sturdier, but it means a client component change, and the branch stays tests and helpers only. The hook is kept on `selenium_workflow_preview_import_26.2_alt_run_button_hook`.
- **`self.__class__.x = ...` in `setup_shared_state` (finding 4).** This is required, since the method runs on the first test's instance only and the class now has two tests. The class-level annotations make the contract explicit, and sibling classes do the same.
- **`_import_workflow_to_run_form` takes a URL but asserts the Dockstore version (finding 5).** Both callers are Dockstore links, and a WorkflowHub caller would fail on that assert, not pass silently. An expected-version parameter would have a single value today.
- **Launch-link URLs are repeated inline (finding 6).** The two new URLs are upstream's existing ones plus `&run_form=true`. Sharing them means rewriting upstream's four tests in a file that has just conflicted.
- **`test_view` now reopens the list and searches (finding 7).** That costs one extra navigation, and gives the new helper a second caller and the test a named workflow in place of "the first card".

Both TRS run-form tests were rerun under Playwright after the change:

```
bash database/tmp/e2e.sh run playwright \
  test/integration_selenium/test_trs_import.py::TestTrsImport::test_auto_import_by_trs_url_run_form \
  test/integration_selenium/test_trs_import.py::TestTrsImport::test_auto_import_by_trs_id_run_form
2 passed, 1 warning in 39.43s
```

`ruff check` and `black --check` pass on the changed file. The public workflow test and `test_view` were not rerun, because their code did not change in this step.

## Details

Scope reviewed: `git diff origin/release_26.2...HEAD` at `6233b0f829c`, covering `client/src/utils/navigation/navigation.yml` (3 selectors), `lib/galaxy/selenium/navigates_galaxy.py`, `lib/galaxy_test/selenium/test_published_workflows.py`, `lib/galaxy_test/selenium/test_workflow_management.py` and `test/integration_selenium/test_trs_import.py`. The surrounding helpers were read as well: `SharedStateSeleniumTestCase`, `WorkflowPopulator.index` and `index_ids`, `navigate_to_published_workflows`, and the sibling shared-state test classes.

### Approval bar

- Structural regression: none. The diff adds one helper, one optional parameter and three tests, and no new layer.
- File size: `navigates_galaxy.py` was already 4,021 lines and grows by 7, and `test_trs_import.py` is 240 lines. No file crosses 1,000 lines because of this branch.
- Spaghetti growth: one new branch (`if tab is not None`) in a 15-line helper.
- Wrappers: `workflow_preview_open` earns its place. It has two callers, it reuses the retrying card search that `workflow_index_open_with_name` already relies on, and it returns the preview container.
- Canonical helpers: one miss, finding 1.

### Findings

1. **Duplicate idiom with a canonical helper available (fixed).** `test_run_from_preview_and_import` used `set(self.workflow_populator.index_ids())`. `_import_workflow_to_run_form` used `{w["id"] for w in self.workflow_populator.index()}` and then `[w["id"] for w in self.workflow_populator.index() if w["id"] not in existing_ids]`. These were the same operation written two ways within one diff, and `index_ids` exists for exactly this. A shared "new workflows since" populator method was considered and rejected: the public test must poll and needs the workflow names, the TRS helper reads once after the redirect, and a method with two callers of different shapes would be a thin wrapper.

2. **Nullable mode on `_workflow_card_action`.** `tab: Target | None = None` with `if tab is not None: self.wait_for_and_click(tab)` is the kind of optional flag this review is meant to question. The underlying cause is that `_workflow_card_action` opens the workflow list itself, so the choice of list has to be passed through it. Three alternatives were weighed:
   - Pass an opener callable such as `self.navigate_to_published_workflows`. This is more indirect for the same single choice.
   - Give `workflow_index_open` the `tab` parameter. The option stays and only moves down one level.
   - Have callers open the list and make the helper search only. This changes `workflow_index_open_with_name`, which has many callers and is outside this branch.

   The parameter as written is the most direct of these. One wrinkle remains: `navigate_to_published_workflows` is now a second way to open the list and click the Published tab.

3. **`preview_run_button: '.workflow-card-preview-modal a[href*="/workflows/run?id="]'`.** This selector depends on the route format, where the neighbouring `preview_import_button` uses a `data-description` hook. The fix is a hook in `WorkflowPublishedButtons.vue`, which the E2E polish step proposed and the coordinator took off the branch to keep upstream's client code untouched. The selector is scoped to the preview modal, and the test asserts the run URL right after the click, so a route change fails loudly at one line.

4. **Shared state written to the class.** The diff rewrites six `self.x = ...` assignments as `self.__class__.x = ...` and adds class-level annotations. This looks like churn but is required: `setup_shared_state` runs once, on the first test's instance, so the class's second test would otherwise raise `AttributeError`. `test_published_pages.py` and `test_histories_published.py` do the same with `type(self).x` and `TestPublishedHistories.x`. The framework docstring calls this simulation "a bit hacky", and a cleaner model belongs in the framework, not in this branch.

5. **Hidden coupling in `_import_workflow_to_run_form`.** The helper takes `import_url` but asserts `source_metadata.trs_version_id == TRS_VERSION_DOCKSTORE`. It mirrors the sibling `_import_workflow_by_url`, which hardcodes `WORKFLOW_NAME`, though that name is the same on both registries and the version is not. It is left because any other registry's caller would fail on that assert.

6. **Inline URL duplication.** The two `run_form=true` URLs repeat upstream's by-URL and by-id launch links. Module-level constants would remove the repetition across six tests, four of which are upstream's.

7. **`test_view` behaviour.** The test used to click the first card's view button on the list it had already opened. It now goes through `workflow_preview_open("TestWorkflow1")`, which reopens the list and searches by name.

Smaller points with no action: `assert len(copies) == 1 and self.name_1 in copies[0]["name"], copies` combines two checks, but the message prints the list, which identifies either failure. `preview_import_button` repeats the `[data-description="workflow import"]` value of an existing `import_link` selector in another section, but it is scoped to the preview modal and so is a different target.
