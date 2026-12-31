Run via Claude Fable 5.2 at default effort.

I acted on the one structural finding of this round: the Report tab selectors and the two Report tab tests repeated the same thing several times over. The six row and item selectors under `invocations.report` are now one `row` sub-component with two selectors, and the two tests share a helper that runs the workflow and opens the Report tab. The branch is still 17 commits in the same order; the change is folded into the two Report tab test commits, and the branch's diff against the base went from 298 to 280 added lines. Nothing in `lib/galaxy/selenium/navigates_galaxy.py` changed.

## What changed

- `navigation.yml`: `input_row`, `output_row`, `input_dataset`, `output_dataset`, `input_collection` and `output_collection` are replaced by a `row` sub-component of `invocations.report`. Its base selector takes the table (`input` or `output`) and the row's label; its one child, `item`, takes `history_content_type` and `id`, the same parameter names `history_panel.item` already uses. The `report` component is down from ten selectors to six (`_`, `component`, `table`, `workflow`, `row._`, `row.item`).
- `test_workflow_invocation_details.py`: `_open_report_tab(invocation_id)` became `_run_and_open_report_tab(workflow, test_data)`, which also creates the history, runs the workflow and returns the invocation. `_wait_for_report_item` now takes the table, label, content type and id, builds the row once and reaches the item through it, so a call site no longer names the label twice or builds two targets. Each test body is now its inputs, its two waits and its screenshot.
- Commit shape: the `row` selectors and both helpers are in the first Report tab test's commit (`7df92f0635b`); the collections test's commit (`0c1908911e1`) adds only the test and `REPORT_LIST_TEST_DATA`, and no selectors.

## Test runs (Playwright, after the final rebase)

- `test_workflow_invocation_details.py -k report_tab`: 2 passed.
- `test_workflow_run.py -k "custom_invocation_report or images_in_report"`: 2 passed.
- `test_workflow_sharing.py::TestWorkflowSharing::test_publish_workflow`: 1 passed.
- A first attempt called the sub-component directly (`report.row(...)`) and both Report tab tests failed with `'SmartComponent' object is not callable`; the fix is `report.row._(...)`, as the editor's `node._(label=...)` does.
- `test_workflow_management.py` and `test_workflow_editor.py` were not rerun, because nothing in `navigates_galaxy.py` changed.
- ruff, black and isort pass on the test file; prettier passes on `navigation.yml`.

## Not acted on

- `navigates_galaxy.py` (4392 lines) and `test_workflow_editor.py` (2779 lines) are far past the 1000-line mark. Both were before the branch, which adds 60 and 25 net lines to them. Splitting either is a project of its own and would collide with the sibling branch that edits the same file.
- `test_undo_subworkflow_upgrade` twice writes `workflow_editor_wait_for_changes(wait_type=JOB_COMPLETION)` followed by `workflow_editor_click_save()`. Passing a wait type through `assert_workflow_has_changes_and_save` would remove the pair but adds an optional parameter to a helper with more than forty callers for the sake of one test.
- `assert_workflow_has_changes_and_save` is named as an assertion but waits. The name is the existing one, used across the editor tests; renaming it is churn outside this branch's purpose.
- `workflow_editor_set_output_hidden` picks its two targets from a dictionary keyed by a boolean. It is compact and reads correctly once; an if and else would be four more lines for the same thing.
- `_workflow_card_action` is now a one-line wrapper over `_with_workflow_card`. It keeps its four existing callers unchanged and names the common case, so it earns its place.
- `REPORT_LIST_TEST_DATA` has the same body as `WORKFLOW_KEEP_SUCCESSFUL_DATASETS_TEST_DATA` under a different input name (`input1` rather than `input_c`). Sharing them would mean templating the input name into a fixture another test file owns.
- `invocations.report.row._` repeats `[data-description="invocation report"]` rather than referring to the report's own base selector. The component format has no way for a sub-component to refer to its parent's selector, and the rest of the file repeats prefixes the same way.
- The `table: '${_} table'` selector matches by tag. It is scoped to the report and only replaces the bare `table` selector the existing test already used.
- A save-finished wait after the confirmation dialog in `test_change_datatype` was not retried, as instructed.

## Details

### Findings on the new code

1. Structural, acted on. The `invocations.report` component held four families of the same selector: a table (input or output) crossed with a kind of item (dataset or collection), plus the two row selectors, each spelling out the full prefix. The calls in the tests then built a row target and an item target from the same label and handed both to `_wait_for_report_item`, which had no way to know they belonged together. The shape of the data is a row and something inside it, and the component format already has that shape: a sub-component with a parameterised base selector and children under it, which is how `workflow_editor.node` works. Using it removes four selectors and the pairing at the call sites.

2. Duplication, acted on. `test_report_tab` and `test_report_tab_with_collections` each opened with the same eight lines: new history, run the workflow, fetch the invocation, open the Report tab. `_open_report_tab` covered only the last step and took the invocation id purely to assert on it. Folding the run into the helper leaves each test with only what differs between them.

3. Checked, no change. `_wait_for_report_item` scrolls the row into view before waiting for the item, because the row loads its item only once it has been in view. The wait is on the row being present and then on the item being visible, with no sleep; the comment now sits on the line that does the scrolling.

4. Checked, no change. `requires_new_published_objects` on `test_publish_workflow` is the existing decorator for tests that leave a published object behind, and it sits under `@selenium_test` in the same order the admin tests use for `@requires_admin`. The test registers its own user and publishes a workflow, so the requirement is accurate.

5. Checked, no change. The three selectors added with the `data-description` commit (`_`, `component`, `table`) are used by the two existing tests in `test_workflow_run.py` that the same commit moves onto them, so that commit stands as a refactor of existing tests.

### Findings on the rest of the diff

6. `workflow_editor_click_save` and `workflow_editor_wait_for_changes` replace two sleeps and a duplicated private helper with waits on state the editor exposes. This deletes code and a concept (`_wait_for_unsaved_changes` in the test file, the copy of the save logic in `workflow_create_new`, and the one in `framework.py`). No finding.

7. `_with_workflow_card` turns the card lookup into one retried function that takes what to do with the card. `workflow_delete_by_name` and `workflow_card_download_href` both run inside the retry instead of holding a card element across it. No finding beyond the wrapper note above.

8. `_workflow_card_named` lost a condition rather than gaining one: an exact title is taken as the list stands, and containment applies only to a single listed card. No finding.

9. `workflow_search_term` is a pure module-level function with a unit test. No finding.

10. `_saved_steps_by_label` replaces four copies of the same four lines in existing tests. No finding.

11. File sizes: no file crosses 1000 lines because of this branch. `test_workflow_invocation_details.py` goes from 336 to 395 lines.

### Commit order

Every commit was checked for names used before they are defined (helpers, fixtures and selectors the branch adds, moves or removes); none is. The nine helper, refactor and test-hook commits come first and each has existing callers; each of the eight test commits adds one test with the helpers and selectors only it needs, and a helper two tests share arrives with the first of them.
