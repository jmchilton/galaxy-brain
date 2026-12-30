Run via Claude Fable 5.2 (claude-fable-5-2) at an effort level not visible to me.

# Polish E2E tests debrief

Added screenshots to the four tests that are the only coverage of their UI, gave the invocation report a `data-description` to select on, and made the two editor tests wait for the save to finish before reading the workflow back.

All changes were folded into the commits they belong to; the branch still has eight commits in the same order.

## Changes

- **Invocation report selector** (`a23aeb63cf2`). `InvocationReport.vue` now puts `data-description="invocation report"` on its root. `invocations.report` and `invocations.report_component` select on it instead of the generic `.markdown-wrapper`, which the edited-reports tab also renders. This is the only client change, and it only adds an attribute.
- **Wait for save** (`bcdefc51b1a`). `test_hide_output` and `test_set_parameter_at_runtime` downloaded the workflow after the fixed sleep in `assert_workflow_has_changes_and_save`. They now call a new `workflow_editor_wait_for_saved()`, which waits for the Save button to be disabled again (`workflow_editor.save_button_disabled`). The editor disables it only once the save has gone through.
- **Screenshots.**
  - `test_report_tab`: `invocation_report_tab`
  - `test_hide_output`: `workflow_editor_output_hidden`
  - `test_set_parameter_at_runtime`: `workflow_editor_parameter_set_at_runtime`
  - `test_publish_workflow`: `workflow_sharing_published` and `workflow_list_published_tab`

I looked at three of the five images (report tab, hidden output, sharing page). They show the right state. In `workflow_sharing_published` the publish switch is caught mid-slide and two success toasts overlap the page; the later screenshot step may want to wait for those.

## Checked, nothing to change

- **Raw selectors.** The new tests and helpers use `navigation.yml` targets only. The new targets are ids, stable classes (`.mark-terminal-visible`, `.mark-terminal-hidden`, `.ui-form-field`, `a.active`) or `data-` attributes; none depends on text or layout.
- **Sleeps.** The new tests and helpers add none.
- **Shared abstractions.** `_workflow_index_search_for_name` and `_wait_for_workflow_card_named` already serve both the card actions and `workflow_card_download_href`.
- **Stock tours.** No tour under `config/plugins/tours` uses a selector this branch changes.
- **Sibling branch.** None of these edits falls in a region `selenium_upload_history_tests` changes in `navigation.yml` or `navigates_galaxy.py`.

## Not acted on

- **The sleep in `assert_workflow_has_changes_and_save`.** About 40 existing editor tests use it. Replacing its sleep with the new wait would be the right fix, but some of those tests may save into a state where the button stays enabled, and all of them would need rerunning. Offered below as a scope idea.
- **`test_workflow_run.py` report tests.** `test_execution_with_custom_invocation_report` and `test_execution_with_images_in_report` wait on a raw `.markdown-component`. They could use `invocations.report_component` now. They are existing tests the branch doesn't touch.
- **Screenshot for `test_download` and the two open-by-name tests.** The workflow list and preview already have other tests.

## Scope ideas

- Use `workflow_editor_wait_for_saved()` inside `assert_workflow_has_changes_and_save` and in `workflow_create_new`, removing two fixed sleeps from every editor test.
- Move the two `test_workflow_run.py` report tests onto `invocations.report_component`.

## Product bugs

None found.

## Results

Playwright, headless, after the final rebase:

- `test_report_tab`, `test_publish_workflow`, `test_hide_output`, `test_set_parameter_at_runtime`: 4 passed.
- `test_workflow_management.py -k "test_open_by or test_download or test_view"`: 4 passed.

`ruff`, `black` and `isort` pass on the changed Python files, and `prettier` on the changed client files. `eslint` reports one warning in `InvocationReport.vue` (`@onEdit` not hyphenated) on a line this branch doesn't change.

Not rerun: the rest of `test_workflow_editor.py` and `test_workflow_invocation_details.py`. Nothing they use changed.
