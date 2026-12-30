Run via Claude Fable 5.2 at default effort.

# Polish E2E tests debrief

Removed the last sleep from the branch's new tests by making `test_set_parameter_at_runtime` wait on the Save button, and moved three tests from page text and bare selectors onto selectors that already exist in the page.

No client file changed in this round. Five `navigation.yml` targets were added, each in the commit that uses it.

## Changes

- **`test_set_parameter_at_runtime` no longer sleeps.** It saved through `save_after_node_form_changes`, which sleeps one second for the step rebuild. The test now saves the layout first and then calls `assert_workflow_has_changes_and_save` directly. After that first save the editor has nothing to save, and the caret click itself changes nothing in the step store: only the rebuilt step coming back from `build_module` does. So Save being enabled again is the rebuild having landed.
  - Checked on the page: after the first save the button stays disabled while the tool form opens and while the rebuild request is in flight, and enables when the response arrives. One `build_module` request is made.
  - Red and green: with that request held back six seconds in the browser, the old flow saved `inttest: 1`, and the new flow saved the `RuntimeValue`.
  - The cost is one extra save, which the branch's save wait makes quick.
- **`test_report_tab` uses selectors in place of report text.** New targets `invocations.report_input_dataset`, `invocations.report_output_dataset` and `invocations.report_workflow` build on markers the page already has: `data-description="input table"`, `data-description="output table"`, `data-label`, the dataset's element id, and `.workflow-display`. All are scoped to the marked report, because the invocation's Inputs and Outputs tabs render the same tables.
- **`test_publish_workflow` uses the owner badge.** New target `workflows.published_owner_badge` (`#g-card-badge-owner-published-${id}`).
- **`test_execution_with_images_in_report` waits on `invocations.report_table`** in place of a bare `table`.

## Checked and left alone

- **Sleeps.** No new test sleeps. `save_after_node_form_changes` keeps its commented sleep for the tests on `dev` that use it. `open_in_workflow_editor` sleeps after the layout click; that is existing code many tests share.
- **Screenshots.** `test_report_tab`, `test_publish_workflow`, `test_hide_output` and `test_set_parameter_at_runtime` each take one or two. I looked at the report and Public workflows images from this round; both show the asserted state.
- **Decorating the DOM.** Nothing further was needed. The report's tables, rows and datasets were already marked.
- **Shared abstractions.** The card lookup, the save wait and `_saved_steps_by_label` are already shared. Nothing new is used twice.

## For the pending decision on a rebuild marker

The pattern used here may cover some of the twelve `dev` tests that call `save_after_node_form_changes`, without client state: save, make the form change, then wait for Save to enable. It holds only when the rebuilt step is the first change to reach the store after a save. A form change that writes to the store at once, such as a label or a post-job action, enables Save before any rebuild. A second form change before the save is also not covered, since Save is already enabled. I did not try it on those tests.

## Test runs

All under Playwright, one process at a time.

- The four changed tests together, three times: 4 passed each time.
- `test_workflow_run.py -k "custom_invocation_report or images_in_report"`, three times: 2 passed each time.
- `test_workflow_management.py` whole at the final commit: 16 passed.
- The four new tests outside that file at the final commit: 4 passed.
- ruff, black and isort pass on the changed Python files, and prettier on `navigation.yml`.
