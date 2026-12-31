Run via Claude Fable 5.2 at default effort.

I recommend a modest expansion: keep everything on the branch, nest the six invocation report selectors under a `report` sub-component, and add one test of the Report tab for a run with a collection input and a collection output. I do not recommend converting the `save_after_node_form_changes` call sites to the save-then-edit pattern, the two run tests, the editor-opening sleeps, a real browser download, or splitting the save wait out. The `data-step-rebuilding` marker should be a follow-up branch built on this one, not part of it.

# Scope evaluation (second round)

Evaluated at `7a2637354f2`: sixteen commits on `bdcf3575aba`, 238 lines added and 73 removed in eleven files. The branch merges cleanly with `jmchilton/selenium_upload_history_tests` (`git merge-tree` exits 0). That branch edits the history, histories and upload regions of `navigation.yml` and the history navigation helpers of `navigates_galaxy.py`; the two recommended changes touch only the `invocations` block of `navigation.yml` and three test files, so the branches stay independent.

I read the code and the debriefs only. Nothing was run.

## Possible Decompositions

The branch is over 100 lines, so here is how it could split. This is for John to decide later; I am not recommending a split. Commit numbers are positions in `git log --reverse bdcf3575aba..HEAD`.

**Infrastructure, then tests (two PRs).**

1. Commits 1 to 9: the card lookup changes, `workflow_search_term` with its unit test, `_with_workflow_card`, delete inside the retry, the Published tab wait, the dropped publish helper, the report marker, the save wait, and `_saved_steps_by_label`. The baseline refactor debrief confirms these stand alone in this order.
2. Commits 10 to 16: the seven tests, each with the helper or selector only it uses. This PR depends on the first.

The first PR would have no new test showing what its hooks are for, apart from the existing tests it speeds up or hardens.

**By area (three PRs that can land in any order).**

1. Workflow list: commits 1 to 6, then 10, 11, 12 and 14 (open by name, card lookup, delete, publish, download).
2. Workflow editor: commits 8, 9, 15 and 16 (save wait, saved steps helper, hide output, runtime parameter). This is the only one that touches `Index.vue`, and the rebuild marker would follow it.
3. Invocation report: commits 7 and 13, plus the two changes recommended below.

Each PR pairs its hooks with the tests that use them. They touch different regions of `navigates_galaxy.py` and `navigation.yml`.

**The save wait alone, then the rest.** Commit 8 as its own PR, because it is the one commit that changes how about eighty existing call sites wait. Commits 15 and 16 depend on it; everything else does not.

## As implemented

Nine helper, refactor and test-hook commits, then seven tests: open by a name with a colon, open by a name of short words, publish from the sharing page, the invocation Report tab, the card's Download link, hide an output, and set a parameter at runtime. The client gains two inert attributes.

| Pros | Cons |
|---|---|
| <ul><li>Meets the request and the coordinator's rule on product code.</li><li>Every helper and selector has a caller, and the first round's two applied expansions closed the gaps that evaluation found.</li><li>All 84 editor tests, the management file and the new tests have passed at this head.</li></ul> | <ul><li>The six report selectors repeat one prefix, and the Report test covers only dataset rows; collections render through a different element.</li><li>Ten existing tests still save after a sleep that the Codex review showed can lose a form change.</li></ul> |

## Nest the report selectors under a `report` sub-component (recommended)

`invocations.report`, `report_table`, `report_component`, `report_input_dataset`, `report_output_dataset` and `report_workflow` each spell out `[data-description="invocation report"]`. A sub-component with `${_}` says it once, as `workflow_editor.node` does.

| Pros | Cons |
|---|---|
| <ul><li>Six entries with one root is what the sub-component form is for, and the collection test below would add two more.</li><li>All six are new on this branch, so nothing outside it has to change.</li></ul> | <ul><li>The neighbouring `invocations` entries are flat and repeat their prefixes, so the block becomes mixed in style.</li><li>Three tests need a rerun for a rename.</li></ul> |

<details>
<summary>What to do</summary>

- In `client/src/utils/navigation/navigation.yml`, replace the six flat entries with a `report:` sub-component of `invocations`, holding `selectors:` with `_: '[data-description="invocation report"]'`, `table: '${_} table'`, `component: '${_} .markdown-component'`, `input_dataset: '${_} [data-description="input table"] [data-label="${label}"] #dataset-${id}'`, `output_dataset` likewise with `output table`, and `workflow: '${_} .workflow-display'`.
- In `lib/galaxy_test/selenium/test_workflow_run.py`, use `invocations.report.component` and `invocations.report.table` (three lines).
- In `lib/galaxy_test/selenium/test_workflow_invocation_details.py`, use `invocations.report._`, `report.input_dataset`, `report.output_dataset` and `report.workflow` (four lines).
- Fold the first three selectors and the `test_workflow_run.py` lines into commit 7 (`226113207db`), and the other three selectors and the Report test's lines into commit 13 (`042efc50d6c`).
- Run `test_report_tab` and `test_workflow_run.py -k "custom_invocation_report or images_in_report"`, plus `test/unit/selenium/test_navigation_components.py`, and prettier on `navigation.yml`.
- Size: about ten lines of YAML rearranged and seven test lines renamed. Risk: low.

</details>

## A Report tab test with a collection input and output (recommended)

`test_report_tab` checks a dataset input and a dataset output. The report's tables show a collection through the same `GenericHistoryItem`, but with a different provider and a different element id, and no test opens a default report that holds one.

| Pros | Cons |
|---|---|
| <ul><li>A new test of the page every invocation shows, on the path the existing test leaves out.</li><li>The fixture exists: `WORKFLOW_WITH_MAPPED_OUTPUT_COLLECTION` has a list input `input1` and a labelled, mapped output `wf_output_1`.</li><li>About thirty lines, all test code and selectors.</li></ul> | <ul><li>One more workflow run, so a minute or two of test time.</li><li>The collection element's id is read from the code, not seen on the page, so the selector needs one look in the browser.</li></ul> |

<details>
<summary>What to do</summary>

- Add `input_collection` and `output_collection` to the `report` sub-component, the same as the dataset pair but ending `#dataset_collection-${id}`. `ContentItem.vue` builds the id as `${item.history_content_type}-${item.id}`; confirm it on the page before relying on it.
- Add `test_report_tab_with_collections` to `test_workflow_invocation_details.py`, after `test_report_tab`. Run `WORKFLOW_WITH_MAPPED_OUTPUT_COLLECTION` through `workflow_populator.run_workflow` with list test data in the form `WORKFLOW_KEEP_SUCCESSFUL_DATASETS_TEST_DATA` uses (`input1:` with `collection_type: list` and two `elements`), `assert_ok=True` and `wait=True`. Take the input collection's id from the invocation's `inputs` (its `src` is `hdca`) and the output's from `output_collections["wf_output_1"]`. Open the invocation and its Report tab as `test_report_tab` does, wait for `report.input_collection(label="input1", id=...)` and `report.output_collection(label="wf_output_1", id=...)`, and take one screenshot.
- If the two tests then share more than the three lines that open the tab, move those lines into a private helper in the test class.
- Put it in its own commit directly after commit 13.
- If the outputs table turns out not to list the output collection, that is a product finding: keep the input half, and list the finding in the debrief without fixing it.
- Run both Report tab tests three times.
- Size: about twenty-five test lines and two selectors. Risk: low.

</details>

## A `data-step-rebuilding` marker (follow-up branch, not this branch)

A counter in the editor's `Index.vue` would mark the Save button while a step rebuild is queued or running, so every save could wait for it and `save_after_node_form_changes` and the rebuild sleeps could go. The recipe is in `earlier_drafts/1/scope_evaluation.md`.

| Pros of adding it here | Cons of adding it here |
|---|---|
| <ul><li>It is the only sound fix for the ten tests that still sleep before saving; the next section shows the test-side pattern does not reach them.</li><li>Commit 8's message would no longer have to admit a gap.</li></ul> | <ul><li>It is new client state, which this branch's rule excludes, and it is the one piece a client reviewer would want to look at separately.</li><li>Nothing on the branch needs it any more: `test_set_parameter_at_runtime` now waits on real state.</li><li>It carries the only medium risk here, a form re-render that raises the marker again after the wait, and checking it means the half-hour editor file several times.</li></ul> |

<details>
<summary>How it should be handled once decided</summary>

If John approves the marker, make it a child branch of this one, since it builds on `workflow_editor_click_save` from commit 8. It is one self-contained commit, so if approval arrives before this branch's PR is opened it could instead be appended after commit 8 with no rework. I would still keep it separate, so that the tests-and-selectors PR is not held up by a review of editor state.

The earlier recipe stands. One point in its favour that I checked: the counter rises when an edit is enqueued, so text typed one character at a time is covered even while later characters wait behind the queue's one second throttle.

</details>

## Convert the `save_after_node_form_changes` call sites to save, edit, wait for Save, save (not recommended)

`test_set_parameter_at_runtime` saves first, makes one form change, and treats Save enabling again as the rebuilt step having arrived. The idea is to do the same at the existing call sites and drop the helper's sleep.

| Pros | Cons |
|---|---|
| <ul><li>No client change.</li></ul> | <ul><li>The pattern needs exactly one rebuild between the two saves, and I found no existing call site that clearly has that.</li><li>Used where it does not hold, it reproduces the fault the Codex review found: Save enables at the first rebuild and the save goes out before the last.</li><li>Converting one or two sites would leave the helper and its sleep in place with two patterns side by side.</li></ul> |

<details>
<summary>The call sites, one by one</summary>

There are ten call sites in `test_workflow_editor.py`, not eleven (lines 208, 237, 254, 274, 308, 337, 381, 390, 786 and 838; the last serves two tests).

- `test_parameter_regex_validation`, `test_int_parameter_minimum_validation` and `test_float_parameter_maximum_validation` add an input and type a label first. Both write to the step store at once, so Save is already enabled before any form change. They then make two to four form changes.
- `test_parameter_editor_save_keeps_validators_the_form_cannot_show` inserts a repeat and types into two fields.
- `test_optional_select_data_field` clicks a checkbox and then types a value.
- `test_multiple_integer_parameter_list_default` and the numeric range helper click two checkboxes and fill several fields.
- `test_data_input_default_location` (two sites) types or clears a URL. Each keystroke is its own form change, and the editor sends rebuilds through a queue that runs the first at once and holds later ones for up to a second. Save would enable after the first character's rebuild.
- `test_tool_form_fill_on_editor_step` is the nearest fit: one field, one character, in a workflow opened with no auto layout. It holds only if `tool_form_fill` does not clear the field before typing, which would be a second change.

The runtime caret is a single click, which is why the pattern is sound in the new test and not in these.

</details>

## Run tests for a hidden output and for a runtime parameter (not recommended)

`test_hide_output` and `test_set_parameter_at_runtime` stop at the saved step. The idea is to also run the saved workflow and check that the history hides the output and that the run form asks for the parameter.

| Pros | Cons |
|---|---|
| <ul><li>Would show the editor's change taking effect in a run, in one test.</li></ul> | <ul><li>Both halves are already covered through the saved format: `test_runtime_parameters_simple` in `test_workflow_run.py` runs a workflow with a runtime value through the run form, and the API tests run workflows with `hide: true` and check the result.</li><li>Each adds a job run to an editor file that already takes over half an hour.</li><li>What the new tests add is the editor control, and the saved step is the direct evidence of that.</li></ul> |

## Replace the sleeps in `open_in_workflow_editor` and `workflow_editor_dismiss_state_upgrade_modal` (not recommended)

Each sleeps one second per editor test: one after the auto layout click and one before checking for the state upgrade modal. Both live in `test_workflow_editor.py`.

| Pros | Cons |
|---|---|
| <ul><li>About two seconds saved in each of 84 tests.</li></ul> | <ul><li>Auto layout has no completion signal in the page, so a wait for it needs a new client hook.</li><li>Every editor test passes through both helpers; a wrong signal would make the whole file flaky for a saving of under three minutes.</li><li>Neither sleep hides a lost edit the way the rebuild sleep does.</li></ul> |

These belong with the rebuild marker, in the same follow-up, where a layout marker could be weighed alongside it.

## A real browser download in `test_download` (not recommended)

The test checks the Download button's URL and that the route answers as an attachment with the workflow's file name. A real download would click the button and read the saved file.

| Pros | Cons |
|---|---|
| <ul><li>Would cover the browser saving the file.</li></ul> | <ul><li>The framework has no download handling on either backend, so this is a new framework feature with two implementations, one of which cannot be run on this host.</li><li>The attachment header assertion added this round already covers what makes a browser save the file.</li></ul> |

Download handling would be worth its own branch with several tests to use it; one workflow test does not justify it.

## Contraction: split the save wait out (not recommended)

Commit 8 changes three shared save helpers and so how about eighty existing call sites wait.

| Pros | Cons |
|---|---|
| <ul><li>The widest-reaching change would be reviewed and reverted on its own.</li></ul> | <ul><li>The two new editor tests read the workflow back right after saving, and the runtime test's wait is built on it.</li><li>It is test infrastructure of the kind the coordinator approved, and the whole editor file has passed with it twice.</li><li>It is already one commit ahead of the tests, so it can be split at PR time with no rework (see the decompositions above).</li></ul> |

## Smaller points from the debriefs (leave as they are)

- **Lookup limits found by Codex.** A name of short words beyond the first page of 24, and a partial name that matches two workflows, still time out. Both are worse on `dev`, and the docstring states the one-page limit. Paging the lookup would be new behaviour no test needs.
- **The unit test of `workflow_search_term`.** It stays; the request named it and it is the only place the longest-part rule is written as an expectation.
- **The Delete wait under Playwright.** A card replaced while its menu opens ends in a timeout, not a retry. The window is the time a drop-down takes to render, and the commit message says so.
- **The second unsaved-changes wait in `test_undo_subworkflow_upgrade`.** The quality review already merged the two waits into one shared helper.

## Summary of what to implement

1. Nest the six report selectors under `invocations.report`, folded into commits 7 and 13, with seven test lines renamed. Low risk.
2. Add `test_report_tab_with_collections` and two collection selectors in a new commit after commit 13. About thirty lines, low risk.

Both are confined to the `invocations` block of `navigation.yml` and to `test_workflow_invocation_details.py` and `test_workflow_run.py`. The branch stays new tests and test infrastructure, with no further client change.
