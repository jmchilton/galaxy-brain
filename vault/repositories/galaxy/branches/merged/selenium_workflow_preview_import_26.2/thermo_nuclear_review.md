Run via Claude Fable 5.2 at default effort.

The review of the expanded branch (head `d7af0650dd1`, 5 files, +106/−11 against `origin/release_26.2`) found no structural regression and nothing worth a code change. No code was changed, so no browser tests were rerun in this step. The eight points below were considered and left.

Not acted on:

- **`tab: Target | None` on `_workflow_card_action` (finding 1).** Which list a card is on is a real dimension of the operation, and My workflows is its natural default. Moving the parameter into `workflow_index_open` would relocate the one branch into a helper with about 50 call sites without deleting it.
- **`_preview_workflow_1_as_user2` both navigates and returns an id snapshot (finding 2).** A context manager pairing the snapshot with the final check would remove the threaded `own_ids`, but it nests the whole test body, including `visit_new_window`, and hides the assertion. The current form is the more direct one.
- **`_assert_one_new_copy` stops polling at the first copy (finding 3).** A second copy arriving later would not be seen. Each test clicks Import once, and the preview test checks only after the import route has answered, so the count is sound for what the tests do.
- **`preview_run_button` matches on `href` (finding 4).** The sturdier selector needs a `data-description` hook in a client component, which is out of scope and already parked on the `run_button_hook` alt.
- **`self.__class__.x = ...` in `setup_shared_state` (finding 5).** Required now that the class has four tests, because the method runs on the first test's instance only. Sibling classes do the same.
- **`_import_workflow_to_run_form` takes a URL but asserts Dockstore metadata (finding 6).** Both callers are Dockstore links, and another registry's caller would fail on the assert, not pass silently.
- **Launch-link URLs repeated inline (finding 7).** The two new URLs are upstream's plus `&run_form=true`; sharing them means rewriting four upstream tests.
- **`test_view` reopens the list and searches (finding 8).** One extra navigation, in exchange for a second caller of the helper and a named workflow in place of "the first card".

Static checks on the four changed Python files at `d7af0650dd1`: `.venv/bin/ruff check` passes and `.venv/bin/black --check` leaves all four unchanged. `mypy` was not judged: invoked on the test files by path it applies strict settings that `mypy.ini` relaxes for `galaxy_test.*` and `integration_selenium.*`, so its output there says nothing about the branch.

<details>
<summary>Full review</summary>

Scope reviewed: `git diff origin/release_26.2...HEAD` at `d7af0650dd1`, covering `client/src/utils/navigation/navigation.yml` (3 selectors), `lib/galaxy/selenium/navigates_galaxy.py`, `lib/galaxy_test/selenium/test_published_workflows.py`, `lib/galaxy_test/selenium/test_workflow_management.py` and `test/integration_selenium/test_trs_import.py`. The Baseline commit's intermediate `_open_preview_of_workflow_1` was read and judged lightly, since the second commit deletes it. Also read: `SharedStateSeleniumTestCase`, `WorkflowPopulator.index_ids`, `workflow_index_open`, `navigate_to_published_workflows`, `workflow_shared_with_me_open`, `_workflow_card_named`, and the sibling shared-state test classes.

### Approval bar

- **Structural regression:** none. The diff adds one public helper, one optional parameter, three selectors, three public-workflow tests with two private helpers, and two TRS tests with one private helper.
- **Code-judo move missed:** none found. Each alternative weighed below moves the same concept elsewhere and deletes nothing.
- **File size:** `navigates_galaxy.py` was 4,021 lines before the branch and is 4,028 after. The test files are 94, 272 and 242 lines. No file crosses 1,000 lines because of this branch.
- **Spaghetti growth:** one new branch, `if tab is not None`, in a 15-line helper.
- **Wrappers:** `workflow_preview_open` earns its place. It has three call sites in two files, reuses the retrying card lookup behind `workflow_index_open_with_name`, and returns the preview container that `test_view` asserts on.
- **Canonical helpers:** the id snapshots in both test files use `workflow_populator.index_ids()`, and the Baseline commit's hand-rolled card click is replaced by `_workflow_card_action` in the second commit.

### Findings

1. **Nullable mode on `_workflow_card_action`.** `tab: Target | None = None` with `if tab is not None: self.wait_for_and_click(tab)` is the kind of optional flag this review exists to question. It also makes a fourth spelling of "open the workflow list and click a tab", next to `navigate_to_published_workflows`, `navigate_to_curated_workflows` and `workflow_shared_with_me_open`. Three alternatives:
   - Give `workflow_index_open` the `tab` parameter and have the card helper forward it. This is the better home for the choice, and the three tab helpers could then share one body. It still relocates the branch rather than deleting it, and it edits a helper with about 50 call sites, plus three unrelated helpers, on a release branch.
   - Pass an opener callable such as `self.navigate_to_published_workflows`. More indirect for the same single choice.
   - Have callers open the list and make the card helper search only. That changes the contract of `workflow_index_open_with_name` and every other `_workflow_card_action` caller.

   The parameter as written is a correct abstraction: the list tab is a property of "find this card and act on it". A consolidation of the tab-opening helpers would be a fair follow-up on `dev`, separate from this branch.

2. **`_preview_workflow_1_as_user2` has two jobs.** It logs in, snapshots the user's workflow ids, opens the preview and returns the snapshot, which the test carries to `_assert_one_new_copy`. A navigation helper returning API state is a mild cohesion smell. The alternative is a context manager that takes the snapshot on entry and asserts on exit. It would indent both import tests in full, nest with `visit_new_window` in one of them, and move the assertion out of sight. The snapshot must be taken after login and before the click, and the helper's docstring and comment say why, so the pairing is readable as it stands.

3. **`_assert_one_new_copy` checks "exactly one" at first sight.** `_wait_on` returns as soon as the filtered list is non-empty, so a duplicate import that landed a moment later would pass. In `test_import_from_preview` the check runs after the import route's message page has rendered, when the import is finished. In `test_run_from_preview_and_import` a single click sends a single request. A settle delay would slow both tests to guard against something neither does.

4. **`preview_run_button: '.workflow-card-preview-modal a[href*="/workflows/run?id="]'`.** The selector depends on the route format where its neighbour `preview_import_button` uses a `data-description` hook. The fix is a hook in `WorkflowPublishedButtons.vue`, excluded from this branch and kept on the `run_button_hook` alt. The selector is scoped to the preview modal and the test asserts the run URL right after the click, so a route change fails at one line.

5. **Shared state written to the class.** Six `self.x = ...` assignments become `self.__class__.x = ...`, with class-level annotations added. `setup_shared_state` runs once on the first test's instance, so the other three tests would raise `AttributeError` without this. `test_histories_list.py` assigns through the class name for the same reason. The framework docstring calls the simulation "a bit hacky"; a cleaner model belongs in the framework.

6. **Hidden coupling in `_import_workflow_to_run_form`.** The helper takes `import_url` but asserts `trs_tool_id` and `trs_version_id` against the Dockstore constants. It mirrors the sibling `_import_workflow_by_url`, which hardcodes `WORKFLOW_NAME`. Expected-value parameters would each have a single value today.

7. **Inline URL duplication.** The two `run_form=true` URLs repeat upstream's by-URL and by-id launch links. Module constants would remove the repetition across six tests, four of them upstream's.

8. **`test_view` behaviour.** The test used to click the first card's view button on the list it already had open. It now calls `workflow_preview_open("TestWorkflow1")`, which reopens the list and searches by name.

Two nits, not raised as findings: `workflow_run.import_button` sits between `run_workflow` and `run_workflow_disabled` in `navigation.yml`, splitting a pair; and `_import_workflow_to_run_form` parses `self.current_url` twice.

</details>
