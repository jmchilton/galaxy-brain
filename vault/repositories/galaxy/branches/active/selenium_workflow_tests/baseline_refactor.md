Run via Claude Fable 5.2 at default effort.

No refactoring of the base branch was performed in this step: the nine helper, refactor and test-hook commits already sit on the base ahead of the seven one-test commits, and the two changes from this round's quality review were folded into two of those nine.

# Refactor baseline evaluation (second round)

Diff base `bdcf3575aba`, head before this round `ecc08b84f00`, head now `7a2637354f2`. Nothing was pushed.

| # | Commit | Kind | What it holds |
|---|---|---|---|
| 1 | `6b3789f0f66` Pick an exactly titled workflow card without waiting for search to filter | helper change | `_workflow_card_named` takes the first card with the exact title from the list as it stands. |
| 2 | `6ea34f9b83b` Search a colon-free part of a workflow's name when opening it by name | helper change | `workflow_search_term`, its unit test, and its one call. |
| 3 | `60dd01b27fb` Let a workflow card lookup do something other than click | refactor | `_with_workflow_card(name, use, tab)` split out of `_workflow_card_action`. |
| 4 | `550dac22201` Find and click a workflow card's Delete item inside the card retry | helper change | `workflow_delete_by_name` on `_with_workflow_card`; `_workflow_card_action` stops returning the card (new this round). |
| 5 | `b32b041efa6` Wait for the Published tab to be active when opening published workflows | helper change | `workflows.published_tab_active` and the wait in `navigate_to_published_workflows`. |
| 6 | `58bac22ee2f` Drop the unused workflow_sharing_click_publish helper | refactor | Removes a helper with no caller. |
| 7 | `226113207db` Mark the invocation report with a data-description for tests | test hook | The attribute on `InvocationReport.vue`; `invocations.report`, `report_table` and `report_component`; the two existing report tests in `test_workflow_run.py` use them. |
| 8 | `863a0532812` Wait for the workflow editor's save to finish instead of sleeping | test hook and refactor | `data-loading` on the editor's Save button; `save_button_idle`; `workflow_editor_click_save`, `assert_workflow_has_changes_and_save` and `workflow_create_new` wait on it; `workflow_editor_wait_for_changes` replaces the editor tests' `_wait_for_unsaved_changes` (new this round). |
| 9 | `02f07107546` Read saved steps by label through one helper in the workflow editor tests | refactor | `_saved_steps_by_label`, used by four existing tests. |
| 10 | `dd3f7895886` Test opening a workflow by part of a name that has a colon | test | `test_open_by_part_of_name_with_colon` |
| 11 | `4d85fe29a8b` Test opening a workflow named in short words beside another | test | `test_open_by_name_of_short_words` |
| 12 | `a954b544de0` Test publishing a workflow from its sharing page | test | `test_publish_workflow` and `workflows.published_owner_badge`. |
| 13 | `042efc50d6c` Test opening an invocation's report from its Report tab | test | `test_report_tab` and the three report selectors only it uses. |
| 14 | `561a3efc5a6` Check where the workflow card's Download button points | test | `test_download` rewritten, with `workflow_card_download_href`. |
| 15 | `3509fadd49e` Test hiding a workflow output from the editor | test | `test_hide_output`, `workflow_editor_set_output_hidden`, the two toggle targets and the shared workflow YAML. |
| 16 | `7a2637354f2` Test setting a tool parameter at runtime from the editor | test | `test_set_parameter_at_runtime`, `workflow_editor_set_runtime_value` and `workflow_editor.parameter_field`. |

Commits 1 to 9 can be split into their own PR without reordering.

## What I checked

- **Every change to existing code is in commits 1 to 9.** Commits 10 to 16 only add: a test, and where needed a helper or selector that this one test uses. The exception is `test_download` in commit 14, which rewrites an existing test that did nothing but click; that is the test's own change.
- **Nothing in a test commit is a refactor that could move down.** The three helpers the test commits add (`workflow_card_download_href`, `workflow_editor_set_output_hidden`, `workflow_editor_set_runtime_value`) are new, and each has one caller. The shared YAML constant arrives with the first test that uses it.
- **Each commit stands on the ones before it.** `navigates_galaxy.py` and `test_workflow_editor.py` compile at every commit. The removed `_wait_for_unsaved_changes` and its replacement change over in the same commit (8). The card returned by `_workflow_card_action` loses its last reader in commit 4, and the return goes in the same commit.
- **The two folds went where the code they touch was introduced**, so no commit was added and the order did not change.

The test runs that cover the folded changes are listed in [thermo_nuclear_review.md](thermo_nuclear_review.md).
