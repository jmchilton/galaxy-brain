Follow-up to 🔀 #24317 - browser tests for publishing a workflow, an invocation's Report tab, the workflow card's Download link and two editor edits, with a wait for the editor's save in place of fixed sleeps; tests and test helpers only.

On `dev`, no browser test publishes a workflow from its sharing page, opens an invocation's Report tab, hides a step's output in the editor or saves a parameter as set at runtime. `test_download` clicks the card's Download button and checks nothing, as its TODO says. The helpers that open a workflow by name can time out on a title with a colon, such as "GTN Training: Workflow Reports", or on a title of short words, when another workflow is listed. Nearly every save in the editor tests is followed by a fixed sleep of one or ten seconds.

| An invocation's Report tab, with collections | An output hidden in the editor | A parameter set at runtime |
| --- | --- | --- |
| ![Invocation page on its Report tab; the Workflow Inputs table has a row input1 holding a list collection and the Workflow Outputs table a row wf_output_1 holding the mapped output collection](screenshots/invocation_report_tab_collections.png) | ![Workflow editor with three steps; the cat step's output out_file1 shows a crossed-out eye, and the editor reports unsaved changes](screenshots/workflow_editor_output_hidden.png) | ![Workflow editor with the constructs step's form open; the inttest parameter is collapsed, which marks it as set at runtime](screenshots/workflow_editor_parameter_set_at_runtime.png) |

***No product behavior changes, and no bug is fixed: the tests pin what `dev` already does. The client changes are two attributes that nothing but tests reads (`data-loading` on the editor's Save button while the editor is loading or saving, `data-description` on the invocation report) and test selectors in `navigation.yml`. The workflow list reads `key:` in its search as a filter by design; only the test helpers change how they search.***

***The first nine commits change test helpers, move existing tests onto them and add the two attributes; each of the eight after them adds or fills in one test.***

| Test | In the browser | Checked afterwards |
| --- | --- | --- |
| `test_open_by_part_of_name_with_colon` | Open a workflow by part of its title, a part with a colon, with an unrelated workflow listed | The preview of the right workflow opens |
| `test_open_by_name_of_short_words` | Open a workflow named in three-letter words, with another listed | The preview of the right workflow opens |
| `test_publish_workflow` | Sharing page → make accessible and publish | Published per the API, and listed under Public workflows with its owner badge |
| `test_report_tab` | Run a workflow, open the invocation, click Report | This run's input and output datasets, by id, in the right table rows; the workflow section lists the step |
| `test_report_tab_with_collections` | The same, on a list mapped over | This run's input and output collections, by id, in the right table rows |
| `test_download` (filled in) | Read the card's Download link, without clicking it | The link is the workflow's download route, which answers as an attachment with the workflow |
| `test_hide_output` | Click an output's eye in the editor, save; click again, save | The saved step gains, then loses, its `HideDatasetAction` |
| `test_set_parameter_at_runtime` | Collapse a tool parameter in the step form, save | The saved tool state holds a `RuntimeValue` |

Both open-by-name tests time out in the card lookup with `dev`'s helpers and pass here. The Report tab test with collections was also run with its output wait pointed at a dataset instead, and failed there.

***The save wait changes what about fifty existing calls of `workflow_editor_click_save` and `assert_workflow_has_changes_and_save` do, and the two dozen `workflow_create_new` calls that save: they return when the Save button stops being marked as loading, not after a fixed sleep, and they fail there if the editor reports the save as failed. Only the sleeps after a save go; those before a save and elsewhere in the editor tests stay.*** All 84 tests in `test_workflow_editor.py` passed with the wait under Playwright, in 2027 seconds against 2653 without that commit, one local run each.

***All eight tests, and all 84 tests in `test_workflow_editor.py` with the save wait, pass under both browser backends: Playwright, the only one pull request CI uses, and Selenium, in a manual run of the weekly Selenium job linked under Risks.***

<details><summary>What the nine leading commits change for test authors</summary>

- **Opening a workflow by name.** `workflow_index_open_with_name`, `workflow_preview_open`, `workflow_run_with_name`, `workflow_bookmark_by_name` and `workflow_delete_by_name` take a card titled exactly as asked from the list as it stands, without waiting for the search to filter. They type the longest colon-free part of the name into the search, since the list reads `key:` as a filter, and a lookup that times out says what it searched for.
- **One card lookup.** `_with_workflow_card(name, use)` searches, waits for the card and retries while the list reloads. Clicking a card action, deleting and reading the Download link (`workflow_card_download_href`) all go through it.
- **Waiting for a save.** `workflow_editor_click_save` clicks Save, waits for `#workflow-save-button:not([data-loading])` and raises with the error modal's text if the editor reports the save as failed. `workflow_editor_wait_for_changes` waits for Save to be enabled. `assert_workflow_has_changes_and_save` does both and moves from the test framework onto `NavigatesGalaxy`. `workflow_create_new` uses it. `_download_current_workflow` in the editor tests loses its ten-second sleep.
- **Published workflows.** `navigate_to_published_workflows` waits for the Public workflows tab to be active.
- **Invocation report.** `invocations.report` selects inside `[data-description="invocation report"]`; the two `test_workflow_run.py` tests that waited on a bare `.markdown-component` and `table` use it.
- **Editor tests.** `_saved_steps_by_label` replaces four copies of the same download-and-index code. The unused `workflow_sharing_click_publish` is removed.

</details>

<details><summary>What the save wait does not cover</summary>

- A workflow with errors asks for confirmation before it saves, so `workflow_editor_click_save` returns with that dialog open and nothing saved. The test fails at its next check of the saved workflow, as it did after the sleep. The dialog opens before the button is marked as loading, so a check for it straight after the click would race.
- Changing a step's form makes the editor rebuild the step through a request that leaves no mark in the page. The one-second sleep before those saves (`save_after_node_form_changes`) stays; removing it needs new state in the client, which is more than this PR's attributes.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- A save that takes longer than the ten-second database wait (times the timeout multiplier) now fails the test at the save. After the fixed sleep the test carried on and failed, or not, at its next check.
- A test that expects a save to fail would now fail in `workflow_editor_click_save`. No browser test in the repository refers to the editor's error modal.
- Pull request CI runs these tests under Playwright only. A [manual run of the weekly Selenium job](https://github.com/jmchilton/galaxy/actions/runs/52727231952) on this branch passed all eight tests and every test in the changed files; its two failures are `test_build_paired_list_swapped` and `test_shift_click_selects_a_range`, in files this PR does not touch and whose helpers it does not change.
- `test/integration_selenium/test_workflow_repository_tool_update.py` calls `assert_workflow_has_changes_and_save` twice; it passed in fork CI's Integration Selenium job, which runs under Playwright.
- `test_download` checks the link and the response, not a click. Playwright has no download handling in the test framework, and Selenium only sets a download directory that no collected test reads.
- An exactly titled card is taken from the current page of the list only. A short title behind 24 newer workflows still cannot be opened by name, as on `dev`.
- `test_publish_workflow` leaves a published workflow behind, so it is skipped where new published objects are not allowed (`requires_new_published_objects`).

</details>

<details><summary>Risk Review Advice</summary>

The part worth a look is the save wait: the `data-loading` attribute in `Workflow/Editor/Index.vue` and `workflow_editor_click_save` in `navigates_galaxy.py`. For a workflow without errors, `loadingWorkflow` is set synchronously in the click handler, so the attribute should be on the button before the driver's click returns. It clears when the saved workflow has loaded back, or when the save fails, which is when the helper looks for the error modal. The other choice to check is `_workflow_card_named`, which now prefers an exact title over waiting for every listed title to contain the name.

</details>

## Context

Builds on 🔀 #24317, which made the open, run, bookmark and delete by name helpers pick the card titled as asked, and on 🔀 #24370's editor helpers. Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), where six of these commits were first written to cover what its `gxui` CLI drives; the CLI is not in this PR. Alternative kept on 🌿[selenium_workflow_tests_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_workflow_tests_alt_original_scope) - an earlier state, without the collection Report tab test, before delete and two run tests moved onto the shared card lookup and report selectors, and before later review fixes to the tests. Alternative kept on 🌿[selenium_workflow_tests_alt_first_expansion](https://github.com/jmchilton/galaxy/tree/selenium_workflow_tests_alt_first_expansion) - an earlier state, before the collection Report tab test and the nested report selectors, and before later review fixes to the tests. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass, the general six and the three for workflow changes.</summary>

- [x] What does the user see when it fails? A developer sees the wait that timed out or the value that was wrong; the exception is a rejected editor save, which only shows up in the test's next check.
  <details>
  <summary>Evidence</summary>

  - `workflow_editor_wait_for_changes` times out on "the workflow editor to have changes to save". The code it replaces was a bare `assert not save_button.has_class("g-disabled")`.
  - The card lookup times out on "a workflow titled [NAME], or only one listed and its title containing that". It does not print the titles it found or the search text it typed.
  - `workflow_delete_by_name` times out on "delete item of workflow [NAME]", and a missing download link fails with "Download button of workflow [NAME] has no href".
  - Selector waits name their selector. A save that never finishes reads "Timeout waiting on CSS selector [#workflow-save-button:not([data-loading])] to become present."
  - `workflow_editor_click_save` returns normally when the server rejects the save or the "Workflow has errors" dialog opens. Its docstring says so. The test then fails later, on a stale saved value for example. The sleep it replaces did not report this either.
  - The other new assertions compare or print the value they read.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the one unit test checks inputs and outputs without mocks, and the E2E tests check what Galaxy shows, serves or saves.
  <details>
  <summary>Evidence</summary>

  | Test | Outcome checked |
  |---|---|
  | `test_search_term_leaves_out_what_the_search_reads_as_a_filter` | Search text for a training workflow's title, a name without a colon and a name with two |
  | `test_open_by_part_of_name_with_colon` | The preview of the right workflow opens with another one listed |
  | `test_open_by_name_of_short_words` | The same, for a name the server's search ignores |
  | `test_download` | The link's address, the attachment header and the workflow served |
  | `test_publish_workflow` | The workflow is published and listed under Public workflows |
  | `test_report_tab`, `test_report_tab_with_collections` | This run's own inputs and outputs, by id, in the right table and row |
  | `test_hide_output` | The saved step gains, then loses, its `HideDatasetAction` |
  | `test_set_parameter_at_runtime` | The saved tool state holds a `RuntimeValue` |

  `test_download` does not click the button, since the test framework cannot receive a browser download. The two editor tests stop at the saved workflow and do not run it.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? N/A for baseline tests; the nine helper, refactor and test hook commits come before the first new E2E test.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. The only product code changes are two attributes that tests select on.
- [x] Who hits this in practice and what is the evidence? Developers writing or running workflow browser tests; the two open-by-name tests time out with `dev`'s helpers.
  <details>
  <summary>Evidence</summary>

  - The workflow list's search reads the text before a colon as a filter, so a title such as "GTN Training: Workflow Reports - Galaxy 101 For Everyone" could not be searched for as typed.
  - The server drops unquoted search words under four characters (`DEFAULT_MIN_RAW_TERM_LENGTH` in `lib/galaxy/util/search.py`), so a name like "Cat run" never narrowed the list.
  - The branch notes record both open-by-name tests timing out on `dev` and passing here, under Playwright.
  - Saves in editor tests were followed by fixed sleeps of 1 or 10 seconds. The notes record the editor test file taking 2027 seconds with the new wait, against 2653 before.
  - On `dev`, `test_download` clicked the button and checked nothing (its TODO said so), and the runtime toggle was only checked for visibility.
  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, mainly keeping the fixed sleeps after a save, which cost time on every save and can still read a slow save too early.
  <details>
  <summary>Others considered</summary>

  - **Selecting the report by its existing `.markdown-wrapper` class.** Pages and tool reports render that class too, so the report has its own `data-description`.
  - **Searching for an exact title with a quoted `name:` filter.** Many callers pass part of a name, so it would need a second search as a fallback. A short title beyond the first page of the list still can't be opened by name, as on `dev`.
  - **A real browser download in `test_download`.** Neither the Selenium nor the Playwright backend has download handling yet.
  - **Removing the sleeps before some saves as well.** The editor rebuilds a step through a request with no marker in the page, so this needs new state in the client. Those sleeps stay.
  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_tests/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep as implemented, with no expansion and no contraction.</summary>

Every helper and selector on the branch has a caller. Two earlier evaluations recommended moving delete onto the shared card lookup, moving two run tests onto the marked report, nesting the report selectors and adding the collection Report tab test; all are in. Left as follow-ups: a marker for the editor rebuilding a step, which needs new client state, and searching with a quoted `name:` filter for an exact title, which would change how every open-by-name call searches. The report lists ways to split the seventeen commits and recommends none.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_tests/scope_evaluation/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>One structural finding in the final round, fixed: the Report tab selectors and tests repeated themselves.</summary>

Six row and item selectors under `invocations.report` became one `row` sub-component with two selectors, and the two Report tab tests share a helper that runs the workflow and opens the tab. The save wait removes four sleeps, a duplicated private helper and a second copy of the save logic. Not acted on: `navigates_galaxy.py` and `test_workflow_editor.py` are far past 1000 lines, as they were before; `assert_workflow_has_changes_and_save` waits but keeps its existing name; `test_undo_subworkflow_upgrade` spells out a longer wait and a save twice instead of adding a parameter to a helper with more than forty callers.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_tests/thermo_nuclear_review/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Every test held up in the final round; the newest, the collection Report tab test, was confirmed red and green.</summary>

With its output wait pointed at a dataset selector for the same id, `test_report_tab_with_collections` passed its input wait and timed out on the output row. Each report wait names the report, the table, the row's label and the item's id, so an item in the wrong table or from another run does not satisfy it. Both open-by-name tests set up a second workflow so a lone card cannot satisfy the lookup, and each times out in the card lookup without its helper commit. An earlier round strengthened four tests; the Report tab test had been running a workflow with no labelled outputs. Not covered: expanding a collection in the report, running a workflow to prove the output is hidden or the parameter is asked for, and a real browser download.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_tests/test_challenges_debrief/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three review rounds, eighteen findings; the last round's five led to two fixes.</summary>

Fixed in the last round: `test_publish_workflow` ignored the opt-out for new published objects, and report rows below the fold never loaded their item, so both Report tab tests scroll the row into view. Fixed earlier: a fallback that could pick the wrong card, the runtime parameter test saving before the step was rebuilt, and the Download test not checking the attachment header. Not acted on: a short title beyond the first page of the list still times out, as on `dev`; the Download test does not click; and a wait for the confirmed save in `test_change_datatype` was tried and backed out, because that test depends on its next click landing before the saved workflow reloads.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_tests/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Nine helper, refactor and test-hook commits sit ahead of eight one-test commits.</summary>

Each of the nine changes existing helpers or existing tests and has existing callers, so each applies to the base on its own. No commit uses a name a later commit defines. Each test commit adds its test plus only the helpers and selectors that test needs; the collection Report tab commit adds only its test and its test data.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_tests/baseline_refactor/). Run via Claude Fable 5.2 at default effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] This is a refactoring of components with existing test coverage.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
