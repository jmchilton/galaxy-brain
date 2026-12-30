Run via Claude Fable 5.2 (claude-fable-5-2) at an effort level not visible to me.

Eight helper, refactor and test-hook commits now sit on the base ahead of seven one-test commits; the branch was eight commits with helper changes and hooks inside the test commits, and two tests in one commit.

# Refactor baseline evaluation

## Result

Diff base `bdcf3575aba`, previous head `0a24c6d7bec`, new head `b198d821172`. Nothing was pushed. The previous head is tagged `swt_pre_thermo` in the worktree.

| # | Commit | Kind | What it holds |
|---|---|---|---|
| 1 | `6b3789f0f66` Pick an exactly titled workflow card without waiting for search to filter | helper change | `_workflow_card_named` takes the first card with the exact title from the list as it stands. |
| 2 | `77db60debb8` Search a colon-free part of a workflow's name when opening it by name | helper change | `workflow_search_term`, its unit test, and its one call in `_workflow_card_action`. |
| 3 | `ce4083ae697` Let a workflow card lookup do something other than click | refactor | `_with_workflow_card(name, use, tab)` split out of `_workflow_card_action`. |
| 4 | `e68df0c2e46` Wait for the Published tab to be active when opening published workflows | helper change | `workflows.published_tab_active` and the wait in `navigate_to_published_workflows`. |
| 5 | `10b8d463926` Drop the unused workflow_sharing_click_publish helper | refactor | Removes a helper with no caller and a selector the page no longer has. |
| 6 | `440143bdca2` Mark the invocation report with a data-description for tests | test hook | The attribute on `InvocationReport.vue`; `invocations.report` and `invocations.report_component`. |
| 7 | `47d5be1416d` Wait for the workflow editor's save to finish instead of sleeping | test hook and refactor | `data-loading` on the editor's Save button; `workflow_editor.save_button_idle`; `workflow_editor_click_save`, `assert_workflow_has_changes_and_save` (moved from `framework.py`) and `workflow_create_new` all wait on it; `_download_current_workflow` loses its sleep. |
| 8 | `d21b637bb6a` Read saved steps by label through one helper in the workflow editor tests | refactor | `_saved_steps_by_label`, used by four existing tests. |
| 9 | `9fd16f74082` Test opening a workflow by part of a name that has a colon | test | `test_open_by_part_of_name_with_colon` |
| 10 | `6d5c7ee43cc` Test opening a workflow named in short words beside another | test | `test_open_by_name_of_short_words` |
| 11 | `8961b9ab96a` Test publishing a workflow from its sharing page | test | `test_publish_workflow` |
| 12 | `2932fe07784` Test opening an invocation's report from its Report tab | test | `test_report_tab` |
| 13 | `509e7a55412` Check where the workflow card's Download button points | test | `test_download` rewritten, with `workflow_card_download_href`, which only it uses. |
| 14 | `f1502f0446e` Test hiding a workflow output from the editor | test | `test_hide_output`, `workflow_editor_set_output_hidden`, the two toggle targets and the shared workflow YAML. |
| 15 | `b198d821172` Test setting a tool parameter at runtime from the editor | test | `test_set_parameter_at_runtime`, `workflow_editor_set_runtime_value` and `workflow_editor.parameter_field`. |

Commits 1-8 can be split into their own PR without reordering. A new helper or target that one test alone uses stays in that test's commit.

## How the work was moved

- **Commits 1 and 2 swapped, and commit 1 rewritten.** The colon commit used to come first and, alone, could pick the wrong card when two titles shared their longest colon-free part. The card rule is now "first exact title, else the only card if it contains the name" (see [thermo_nuclear_review.md](thermo_nuclear_review.md)), which does not depend on what was searched. With that first, the colon commit only changes the text typed into the search box.
- **Commit 3 is new.** The old download commit added two private helpers so that it could repeat the search, wait and retry of `_workflow_card_action`. That shared part is now a refactor of the existing helper, ahead of the tests.
- **Commits 4 and 5 came out of the publish test's commit.** Both change existing helpers. Commit 4 has an existing caller, `test_published_workflows.py`.
- **Commit 6 came out of the report test's commit.** It is the only client change that test needs.
- **Commit 7 took the `data-loading` hook out of the last test commit** and gave it to the three existing save helpers.
- **Commit 8 is new**, from the duplication the two editor tests added to.
- **The last test commit was split in two**, one test each. The first carries the workflow YAML both use.

## Each commit on its own

Checked out as a detached head, with the client files touched so Vite reloaded them, under Playwright:

| At commit | Run | Result |
|---|---|---|
| 1 | `test_view`, `test_workflow_delete`, `test_workflow_bookmark_and_delete_by_exact_title`, plus the two new open-by-name tests from the branch head | 4 passed; the colon test failed, as it should before commit 2 |
| 2 | the same five | 5 passed |
| 3 | all of `test_workflow_management.py` as it is at that commit, and `test_workflow_run.py::test_expanded_execution_of_simple_workflow` | 15 passed |
| 5 | `test_published_workflows.py` | 4 passed |
| 7 | eight editor tests that save in each of the three ways (`test_basics`, `test_edit_annotation`, `test_edit_name`, `test_edit_license`, `test_data_input`, `test_existing_connections`, `test_editor_tool_upgrade_message`, `test_multiple_integer_parameter_connections`) | 8 passed |

Commits 4 and 6 add a wait and an attribute; commit 6 has no caller until commit 12. Commit 8 and the test commits were run at the head (results in the review debrief). For the test commits I checked by reading that each uses only helpers and targets from itself or an earlier commit:

- 9 and 10 use `workflow_preview_open` only.
- 11 uses `navigate_to_published_workflows` (commit 4) and helpers already on `dev`.
- 12 uses `invocations.report` and `report_component` (commit 6).
- 13 adds its own helper on top of `_with_workflow_card` (commit 3).
- 14 uses `_saved_steps_by_label` (commit 8) and the save wait (commit 7).
- 15 uses the YAML from 14 and `collapse_icon`, which is on `dev`.

`ruff check` and `black --check` pass on every Python file each commit touches. The rebuilt head's tree is identical to the tree the review produced and tested.
