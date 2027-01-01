Fix 🎯 #19918 - a rerun that replaces a failed job now takes its place in the history, the workflow run and the output collections.

| Before | After |
| --- | --- |
| ![Step 2 of the workflow run is red and says "failed", and the history has datasets 1 and 3, but no 2](screenshots/BEFORE_run_and_history_after_rerun.png) | ![All steps of the workflow run are green, and the history has datasets 1, 2 and 3](screenshots/AFTER_run_and_history_after_rerun.png) |

The same workflow, after the same rerun of step 2 with **Resume dependencies from this job?** The rerun worked, and step 3 used its output. On the left, the workflow run still says "failed", and the history has no dataset 2 at all: neither the failed one nor the new one.

## What changes

| After a rerun that replaces a failed job | Before | Now |
| --- | --- | --- |
| **History** | ❌ The new output is hidden, like the failed one | ✅ It shows in the failed one's place, with the same number |
| **Workflow run:** the step, the outputs, the job counts | ❌ The failed job and its output, unless the step was mapped over a collection | ✅ The rerun and its output, also in and around subworkflows |
| **Steps scheduled later,** for example after a pause | ❌ Get the failed dataset and stay paused | ✅ Use the new one |
| **Output collections** | ❌ With several, every second one kept its failed elements. Elements that a tool discovers weren't replaced | ✅ All have the elements of the rerun ([one exception](#known-limits)) |
| **Failed last step of a workflow** | ❌ The form only had an option to replace it if it made a collection | ✅ "Replace the failed job in the workflow run?" |
| **The rerun can't take the failed job's place** | ❌ Only some reasons were checked. After other errors it ran anyway, and only the log said so | ✅ It isn't submitted, and the user sees why |

***This isn't only about workflows: the history and the collections change for every rerun with this option. Reruns without it stay as they were.*** One change reaches every history panel: which of several items with the same number is on top ([details](#smaller-changes)).

***The workflow run then only shows the rerun, not that a job failed first.*** It does so as soon as the rerun is submitted, also if that fails too; then it can be rerun again. Steps mapped over a collection already work like this. The failed dataset stays in the history as a hidden item, and its job can be opened from there.

<details><summary>Pictures of the form and the history</summary>

The form offers to replace a failed last step:

![The rerun form of a failed job with the option "Replace the failed job in the workflow run?" switched on](screenshots/tool_form_replace_failed_job_in_workflow_run_cropped.png)

The new dataset 2 is in the place of the failed one, which the button with the small 1 shows below it:

![The history with a green dataset 2](screenshots/history_panel_replaced_failed_dataset.png)

</details>

## Smaller changes

- **Only the owner of a job is offered the option.** Others saw it too, but were refused after submitting.
- **Items with the same number:** the history panel now puts the visible one on top. It took the oldest, so an open history kept showing the failed dataset. The button for the others says "Show hidden items with the same number" instead of "Show converted items".
- **A rerun in another history** hides nothing, neither the failed output nor the new one.
- **A rerun with other outputs** than the failed job, because of changed settings, now replaces those that both have, and shows an additional dataset. Before, an additional output stopped the replacement with an error in the log, and was hidden.

## Known limits

- ***A mapped-over tool that discovers the elements of its output collection still can't be replaced, as before.*** In a test on PostgreSQL, the rerun failed before it started, with and without this branch. Rerun without the option instead.
- Jobs that wait for collection elements which the failed job discovered itself stay paused.
- A workflow run that was already complete keeps the job counts stored then, and its actions on completion don't run again. Failed and waiting jobs count as finished, so most runs are complete by then. The run's page counts live.
- The name, tags and datatype that a mapped-over step sets are lost on a rerun, as before.
- If a first rerun leaves out an output, a second one can't replace it in the run.
- ***Older workflow runs aren't repaired.*** Nothing recorded which job was a rerun of which.

<details><summary>How it works</summary>

The code moved from one long method of `DefaultToolAction` to `lib/galaxy/tools/actions/rerun.py`, with one function for each thing the rerun takes over. It all happens in one transaction, so a rerun that fails to take over leaves nothing half changed.

- **Workflow run:** the step gets the new job. `WorkflowInvocation.replace_datasets` replaces the datasets in the step outputs, the run outputs and the recorded inputs, for the outermost run and all its subworkflows.
- **Output collections:** if the rerun makes the same elements, they're replaced in the old collection. Otherwise the collection gets the contents of the rerun's.
- **Permissions:** new datasets keep their own. A rerun by someone else is refused, as before, and an API test checks that it doesn't change the run.

</details>

<details><summary>Reading it by commit</summary>

| Commits | What |
| --- | --- |
| `345aa6dc8cc` | A test that passes before the fix |
| `8b6184c3b8c`, `bdec757ccbe`, `7d1c678a535` | Refactoring, with the move to `rerun.py` |
| `a23cbb20fda`, `1a50a27bc9f`, `8cf1c448320` | Small fixes: all collections, other outputs, refuse instead of log |
| `f62e22399ce`, `5d88c6ea344` | **The history** (🎯 #19918), first in the client, then on the server |
| `1be900310cc` | **Output collections** |
| `bf07ecee9b6` | **Workflow runs** |
| `8d7d282ae9e`, `828bb2a3fe5` | **The form** |
| `f9d893c8e37`, `59c63bec8eb` | Two corrections for mapped-over jobs from the last review. The first is for a mistake in `7d1c678a535` |

About 70% of the added lines are tests.

</details>

## Merge Forward Advice

**26.1:** two small conflicts. Keep `v-g-tooltip` with the new title in `ContentItem.vue`, and both annotations in `model/__init__.py`.

***26.2 and `dev` need a port by hand:*** nine or ten files conflict, and the old remap function, which changed there, is gone here. Please check that these end up in `rerun.py`:

- 🔀 #25106 also updates the `tool_state` of waiting jobs (26.2).
- 🔀 #25085 doesn't copy some actions of the failed job, and runs `job_callback` after the remap (`dev`).

<details><summary>The other conflicts</summary>

- `ToolForm.vue` was rewritten: add the new title and help there.
- `history.utilities.js`: take `mergeItem`, without Vue's `set`.
- `test_workflow_rerun.py`: use `tool_form_set_switch` instead of `_toggle_boolean`.
- The open draft 🔀 #25632 (26.2) changes the check that both jobs use the same tool, which is now in `_get_job_to_replace`.

</details>

## Risks

The code can be changed back, but not the runs, histories and collections that reruns changed in the meantime: nothing records that a job was replaced.

<details><summary>Risk Details</summary>

- Workflow runs, their reports and exports name the rerun, also if its settings were changed.
- The history changes for every rerun with the option, in a release branch.
- The choice between items with the same number runs for every history, also for converted datasets.
- Reruns that started in spite of an error are now refused. They still work without the option.
- `job_remap` in the response of the tool form API can have a new value, `job_in_workflow_run`.

</details>

<details><summary>Risk Review Advice</summary>

Look most closely at `_take_over_output_collections` and `_has_same_elements` in `rerun.py`. They decide whether a collection is repaired or gets the contents of the rerun's.

In the client, `chooseMainItem` in `history.utilities.js` is short, but every history panel uses it.

</details>

## Context

Builds on 🔀 #5247, which let mapped-over steps follow a rerun. Alternative kept on 🌿[rerun_job_invocation_link_26_0_alt_original_scope](https://github.com/jmchilton/galaxy/tree/rerun_job_invocation_link_26_0_alt_original_scope) - only the link between the workflow run and the rerun, without the changes to the history and the form. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope after one expansion, and close two small gaps for mapped-over jobs.</summary>

The expansion added the history (🎯 #19918), the option for a failed last step and whole output collections. Both gaps are closed. The evaluation also lists ways to split the branch, for example into reruns in general and workflow runs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/scope_evaluation/). Run via Opus 5.6 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The structure is right, and nothing blocks the branch.</summary>

It led to five simplifications, for example one function that decides what the history shows, and one comparison of old and new collection elements. No file passes 1,000 lines because of the branch.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/thermo_nuclear_review/). Run via Opus 5.6 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>The API tests it checked fail at their own assertions without the code they test.</summary>

This was tried by changing the code in several small ways. One test was added, two were extended, and four unit tests were dropped because they proved little. Not covered: a failed job that discovers the elements of a flat list, and jobs that wait for an element of a collection that is replaced as a whole.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/test_challenges_debrief/). Run via Opus 5.6 at high effort.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>One change was needed, in the client: fetching unchanged items again no longer rebuilds the list.</summary>

With 20,000 items in the history, such a rebuild took 72 ms. On the server, comparing two collections of 10,000 elements takes 0.15 to 0.27 s on PostgreSQL, once for each collection when the rerun is submitted. Opening the rerun form costs at most one more short query for a failed job.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/performance_challenges_debrief/). Run via Opus 5.6 at medium effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three findings: two fixed, one very rare case left.</summary>

Fixed: a rerun with the same elements in another order kept the old order, and an additional output of a mapped-over job was hidden. Left: if a first rerun leaves out an output, a second one can't replace it in the run. It read the code and ran no tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>A baseline test and three refactorings come before the fixes.</summary>

The old method is split into one function for each thing the rerun takes over, in a module of its own.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/baseline_refactor/). Run via Claude Opus 5.6.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass.</summary>

- [x] What does the user see when it fails? If the rerun can't take the failed job's place, it isn't submitted and the tool form shows the error.
  <details>

  - **Known reasons**, such as another tool or a job of another user, have their own message, for example "Cannot remap job dependencies for job not created by current user." The form stays open and shows it in a dialog titled "Job submission failed."
  - **Unexpected errors** show in a dialog titled "Job submission rejected.", as "Error executing tool with id ...". Before, they were only logged and the rerun started anyway.
  - **Nothing is half done:** the changes are rolled back (`DefaultToolAction.execute`). `test_failed_remap_changes_nothing` checks that no job is added, and that the waiting job and the failed dataset stay as they were.
  - **What the user can do:** rerun without the option.
  - **Fewer refusals:** the form only offers the option to the owner of the failed job.
  - No test checks the dialogs themselves. This was read from `ToolForm.vue`, where the branch doesn't change the error handling.
  </details>

- [x] Is the diff free of unrelated or stale generated changes? Yes!
  <details>

  All 15 files were checked. No generated file is changed. These are the changes whose reason isn't obvious:

  - **`dependent_jobs` in `model/__init__.py`:** only the type annotations moved. `rerun.py` uses the relationship of history datasets, which had the type for library datasets.
  - **`_select_recursive_invocation_ids`:** taken out of an existing method, and used again by `replace_datasets`.
  - **`Job.hide_outputs`:** removed, because nothing calls it anymore.
  - **Tooltip in `ContentItem.vue`:** "Show converted items" is now "Show hidden items with the same number", because a replaced failed dataset is listed there too.
  - **`_toggle_boolean` in the browser test:** renamed, because the new test also uses it for the tool form. It now waits for the switch to stop moving.
  </details>

- [x] Are unit tests not just testing the literal implementation? Yes, they check results. One also counts SQL statements, and one makes an internal function fail.
  <details>

  - **`test_replace_datasets_of_invocation`** checks which datasets the run and another run refer to afterwards. It also expects exactly 3 `UPDATE` statements, so that the number doesn't grow with the number of datasets. That assertion depends on the implementation.
  - **`test_failed_remap_changes_nothing`** patches `_take_over_workflow_step` to raise an error, because it's the last step. What it checks is the state in the database, and that a second try works.
  - **`test_failed_mapped_over_job_without_outputs_is_remappable`** checks the value that the form gets.
  - **`historyItemsStore.test.ts`** uses the real store and checks which item is shown and what is below it.
  </details>

- [x] Are baseline tests in their own leading commits (if applicable)? Yes.
  <details>

  `345aa6dc8cc` is the first commit and only touches tests. It shows that a rerun by another user is refused and doesn't change the run. The three refactoring commits come next. Every other new test is in the commit of the change it tests. Two corrections from polishing come last, each with its test. The first fixes a mistake in `7d1c678a535`, and isn't folded in because the branch was already pushed.
  </details>

- [x] Are the comments free of excess archeology? Yes.
  <details>

  Every added comment and docstring was checked. They explain the order of steps, why a list is copied, why an id is set instead of the job, which outputs stay visible, or what a test case stands for. Comments that came along with moved code are unchanged, or nearly so. What was wrong before is only in the commit messages.
  </details>

- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

- [x] Which existing workflows change behavior (if any)? None when they are run. A run changes only if a failed job in it is rerun with the option to replace it.
  <details>

  After such a rerun:

  - **Plain steps** get the new job and its outputs, as mapped-over steps already did. The run no longer names the failed job.
  - **Steps scheduled later** use the new output instead of the failed one.
  - **Output collections** get the elements of the rerun, for all outputs of the job. The exception is a mapped-over tool that discovers its elements.
  - **The history** shows the new output with the number of the failed one. This also applies to reruns outside of workflows.
  - **A failed last step** can now be replaced from the rerun form.

  Runs in which a job was already rerun aren't updated.
  </details>

- [x] Who hits this in practice and what is the evidence? Anyone who reruns a failed job with "Resume dependencies from this job?". One user reported the history part twice, and we found the workflow part ourselves.
  <details>

  - **History:** 🎯 #19918 (24.1) and 🎯 #14781 (22.01, seen again on usegalaxy.eu, closed as a duplicate) are from the same user, with recordings. The older one is about a workflow.
  - **Workflow run:** found while working on Galaxy, and reproduced through the API on `release_26.0` and `dev`.
  - There are no numbers on how often the option is used.
  </details>

- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: only linking the run to the rerun, or keeping the failed job in the run.
  <details>

  - **Only link the run, without the history and the form:** the run would turn green while the history shows neither output, and a failed last step couldn't be replaced from the form. This version is kept as a branch, in case the other changes are unwanted in a release branch.
  - **Keep the failed job in the run and store which job replaces it:** needs a new column, and everything that reads a step's job or outputs would have to follow it.
  - **Replace the job only once the rerun has succeeded:** the run wouldn't show that the step is running again, and mapped-over steps already switch on submission.
  - **Existing approach:** the branch extends what mapped-over steps already did, instead of adding a second mechanism.
  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rerun_job_invocation_link_26_0/pr_checklist/). Run via Opus 5.6 at high effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
