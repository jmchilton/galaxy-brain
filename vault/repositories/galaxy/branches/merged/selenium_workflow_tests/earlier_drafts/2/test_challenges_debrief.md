Run via Claude Fable 5.2 at default effort.

# Test challenges debrief

Four tests were strengthened so that each fails when the thing it names breaks: `test_download`, `test_report_tab`, `test_publish_workflow` and `test_set_parameter_at_runtime`. Nothing was dropped. The unit test of `workflow_search_term` stays, as already decided.

Every change was folded into the commit of its test, so the branch is still sixteen commits in the same order.

## What changed

- **`test_download` asserts the attachment header.** The test fetched the card's download route and checked only the JSON name. It now also asserts that the response's `Content-Disposition` starts with `attachment; filename="Galaxy-Workflow-TestWorkflow1`. No API test covers that header for `format=json-download`. Red check: the same route without `format=json-download` answers with no `Content-Disposition` at all and `application/json`, so the assertion fails when the header is lost.
- **`test_report_tab` asserts each section through its own selector.** It asserted "Workflow Inputs", "text_input" and "split_up" anywhere in the report text. The first is a static heading and the other two are also printed by the workflow section, and the workflow it ran had no labelled output, so the outputs section was empty and unchecked. The test now runs `WORKFLOW_WITH_OUTPUTS` and waits for three things inside the report: the row labelled `input1` in the inputs table holding this run's input dataset, the row labelled `wf_output_1` in the outputs table holding this run's output dataset, and the workflow card listing the step `first_cat`. The dataset ids come from the invocation. Red check: on the report of the old workflow the outputs table has no row and no dataset, so the new output wait would time out there, where the old assertions passed.
- **`test_publish_workflow` asserts something only the Public workflows list shows.** It waited for the card menu of the workflow's id, which the owner's My workflows list renders too, and that list is on screen just before the tab switches. It now waits for the card's owner badge (`workflows.published_owner_badge`), which a card has only under Public workflows. I checked on the page that My workflows renders no such badge for the same published workflow.
- **`test_set_parameter_at_runtime` waits on real state.** See the polish debrief for the detail. With the step rebuild held back six seconds in the browser, the old flow saved `inttest: 1` and would have failed its assertion; the new flow saved the `RuntimeValue`.

## Each test, challenged

There are no "Baseline tests" commits, because nothing here pins behaviour ahead of a product change. For a test of existing product behaviour, failing without the branch means failing if the feature broke.

- **`test/unit/selenium/test_workflow_index.py`.** One test of a pure function, with no mocks and no stand-in objects. By the process's rules it would be dropped, as a dedicated file for a small piece of test infrastructure that `test_open_by_part_of_name_with_colon` also covers end to end. It stays because the original request named it. It passes.
- **`test_open_by_part_of_name_with_colon`.** Without the colon-free search term the list's search reads `Colon:` as an unknown filter, lists nothing, and the helper times out waiting for the card. The second workflow keeps a single unfiltered card from satisfying the lookup early. Unchanged.
- **`test_open_by_name_of_short_words`.** Without the exact-title pick the helper waits for a list that the server never narrows, and times out. The name is random, so a rerun against the same user does not collide. Unchanged.
- **`test_download`, `test_report_tab`, `test_publish_workflow`, `test_set_parameter_at_runtime`.** Changed as above.
- **`test_hide_output`.** It toggles the eye icon, saves, and reads the saved step's `HideDatasetActionout_file1`, then does the reverse. The toggle changes the step store directly, so the wait for Save to enable is a real wait. Unchanged.
- **The four tests that now use `_saved_steps_by_label`.** A refactor with no change to what they assert. Not rerun in this round.
- **The two `test_workflow_run.py` report tests.** `test_execution_with_images_in_report` waited for any `table` on the page; it now waits for a table inside the marked report (`invocations.report_table`). Folded into the commit that marks the report.

There are no API or integration tests on the branch, so there were no populator or HTTP helpers to challenge. The Selenium tests set up through populators and use the browser only for what they test.

## Missing E2E coverage

These are recommendations only; none was implemented.

- A run that proves a hidden output is hidden: `test_hide_output` stops at the saved step.
- A run that asks for the parameter set at runtime: `test_set_parameter_at_runtime` stops at the saved step.
- A report with a collection input or output. The report tables render collections through a different element than datasets.
- A real browser download of the workflow file, which needs download handling the framework lacks on both backends.

## Test runs

All under Playwright against the running Galaxy and Vite, one process at a time.

- The four changed tests together, three times: 4 passed each time.
- `test_workflow_run.py -k "custom_invocation_report or images_in_report"`, three times: 2 passed each time.
- `test_workflow_management.py` whole at the final commit: 16 passed.
- `test_publish_workflow`, `test_report_tab`, `test_hide_output` and `test_set_parameter_at_runtime` at the final commit: 4 passed.
- `test/unit/selenium/test_workflow_index.py` and `test_navigation_components.py`: 12 passed.
