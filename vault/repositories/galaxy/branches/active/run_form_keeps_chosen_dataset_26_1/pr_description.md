Fix workflows running on the wrong dataset without a message - when the history changed, the run form swapped a chosen older dataset for the newest one.

In both pictures, the user had chosen `5: sample_05.txt`. Then another job finished:

| Before | Now |
| --- | --- |
| ![The input holds 61: other_job_output.txt, with a green tick](screenshots/before_2_replaced.png) | ![The input still holds 5: sample_05.txt](screenshots/after_2_kept.png) |

Nobody touched the form in between. The green tick stayed on, there was no message, and **Run Workflow** ran the workflow on the output of the other job.

It happens when the chosen dataset isn't among the 50 newest ones that the input accepts. It's a regression in 26.1: since 🔀 #22643 the form loads its options in pages, and each change of the history throws away all but the first page. We know of no user report, but the form gives users nothing to notice.

| What the user does | Before | Now |
| --- | --- | --- |
| Chooses an older dataset or list, then the history changes | ❌ the newest one | ✅ kept |
| The same for an **optional** input | ❌ "Nothing selected" | ✅ kept |
| Chooses 4 datasets, 2 of them older | ❌ only the 2 newer ones | ✅ all 4 |
| Opens a landing page that names an older dataset | ❌ the newest one from the start, or an error, depending on the format of the request | ✅ the one it names |
| Reruns an invocation with an older dataset | ❌ the newest one | ✅ the original one |
| Chooses an older dataset in a tool step of the expanded form | ❌ impossible, the newest one comes back | ✅ kept |
| Switches between the simple and the expanded form | ❌ the newest one | ✅ kept |

The last row is a second fix: Fix 🎯 #11136 - **Expanded workflow form** resets the chosen inputs. Two users reported it there, one of whom "spent way too long not noticing it". That one is older, from 20.09.

***The form never swaps a choice now.*** If a chosen dataset can't be used any more, its input says why and the workflow can't be run until the user chooses again:

![Dataset 1 has been deleted. Please choose another one. The run button is disabled](screenshots/workflow_run_chosen_dataset_deleted.png)

(The picture is from a rerun, so the button says **Rerun Workflow**.)

<details><summary>What happens to a choice in each case</summary>

| The chosen dataset or collection | The input | The run |
| --- | --- | --- |
| is only too old for the first page, or hidden | keeps it | allowed |
| was converted to the format of the input by another job | keeps the original | allowed |
| was deleted or discarded, failed, or doesn't fit the input | keeps the name and says why | blocked |
| isn't in the current history | looks empty and says why; the choice is back once its history is | blocked |

An optional input that lost its dataset blocks the run too, until the user picks another one or empties the input. Otherwise the workflow would run without data that was asked for.

</details>

***An input that nobody touched is not a choice.*** It starts on the newest dataset, keeps it when newer ones arrive, and takes the newest one of another history if the user goes there. That is also so if the user only clicked the dataset that was already selected, because the select reports nothing then. But if its dataset is deleted or fails, the run is blocked here too, because the user has seen its name.

***Tool forms aren't fixed here.*** They already keep an older dataset, but still lose:

- an older collection (🎯 #24219, whose fix is on the server),
- a dataset that another job converts to the format of the input.

***Three small things do change in tool forms:***

- Several datasets that were set to **Unlinked** stay unlinked when a form opens with them.
- A validation message goes away when its reason does.
- A chosen dataset without the tag that its input asks for is kept.

<details><summary>Other limits</summary>

- **If looking up the chosen datasets fails when the form opens,** the input looks empty and says that the dataset isn't in this history, although it may be. The run is blocked. The next change of the history puts it right.
- **A search or scroll reads at most 10 pages** at a time. If hardly anything fits, scrolling again goes on.
- **Changes in tool steps** aren't taken along to the simple form, which can't hold them.
- **After the user switches a conditional in a tool step,** the inputs of the new case get no new options, and choices in them aren't checked. After a change of history they can still hold a dataset of the old one. That was so before.
- **Column definitions of sample sheets** aren't compared, because the summary of a collection doesn't have them.
- **The new messages** aren't translated.

</details>

<details><summary>How it works</summary>

- **Look up first, then reload.** Before a run form takes new options, it looks up the chosen items that they lack by ID in the history, 100 in one request, and adds them. If everything chosen is on the first page, there is no extra request. (`chosenItems.ts`)
- **The form knows where a value comes from.** An input reports whether it took the first option by itself or somebody chose it. A choice is never replaced.
- **Landing requests and reruns** are read before the form opens, for both forms, and in both formats that a landing request can have. (`startValues.ts`)
- **Search and scrolling** offer only collections that the input takes. Before, the form offered some that the lookup would now refuse. Both forms share this code. (`historyOptions.ts`)
- **Only the client changes.**

</details>

## Merge Forward Advice

This will conflict with `release_26.2` and `dev`, mostly because three of the run form's components were rewritten with `<script setup>` there. ***On `dev`, some lines merge without a conflict and are still wrong,*** because `FormData.vue` now has `modelValue` instead of `value`. There are no design decisions in the conflicts.

<details><summary>Advice for the merge</summary>

- **`WorkflowRunForm.vue`, `WorkflowRunInputStep.vue`, `WorkflowRunDefaultStep.vue`:** take the newer file and add by hand
  - the `value-origin` event in the first two, and in the first also the workflow parameters in `update:inputValues` and `data-description` on the button,
  - `loadHistoryOptions` in the second, in place of its own code,
  - the lookup in `onUpdate` in the third, with `pinned`, `missing` and `options_meta`.
- **`WorkflowRunDefaultStep.test.js`:** its new tests belong in `WorkflowRunDefaultStep.test.ts`.
- **`WorkflowRun.vue`, `WorkflowRunFormSimple.vue`, `utilities.js`, `navigation.yml` and the Python tests:** keep both sides.
- **`FormData.vue` on 26.2:** only the imports conflict. `BAlert` isn't needed any more.
- **`FormData.vue` on `dev`:** combine both sides. Keep `defaultLocation` and `acceptsEmpty` from `dev`, also in the select's `:optional`, and use `acceptsEmpty.value` in `defaultOption`. Take the rest from here, and rename `props.value` to `props.modelValue` and the event `input` to `update:modelValue`, also where Git reports no conflict and in the new tests of `FormData.test.ts`.
- **`FormSelect.vue` and `FormElement.vue` on `dev`:** the same rename. `FormElement` no longer uses `linkify` for its alerts.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). No API changes, and nothing that is stored changes.

<details><summary>Risk Details</summary>

- **Runs are blocked where they weren't before,** if the dataset in an input was deleted or failed, also one that the form picked itself, or if a chosen one is in another history. Until now these runs used another dataset, or none for an optional input.
- **Tool forms share `FormData`, `FormSelect` and `FormDisplay`,** so a mistake there would reach them.
- **It's a large change for a release branch.** Two thirds of the added lines are tests. The smallest useful fix is kept on a branch of its own, see Context.

</details>

## Context

Fixes a regression from 🔀 #22643 and builds on 🔀 #23384, which fixed loading further pages in the run form. Reruns in the expanded form now start on the original inputs, which is one part of 🎯 #24176. Alternative kept on 🌿[run_form_keeps_chosen_dataset_26_1_alt_original_scope](https://github.com/jmchilton/galaxy/tree/run_form_keeps_chosen_dataset_26_1_alt_original_scope) - without the fix for #11136 and the filter for searches. Alternative kept on 🌿[run_form_keeps_chosen_dataset_26_1_alt_values_requests_only](https://github.com/jmchilton/galaxy/tree/run_form_keeps_chosen_dataset_26_1_alt_values_requests_only) - reads only one of the two formats of landing requests. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

***The checks on tests, structure and performance ran before the last 50 lines or so were added, and weren't repeated for the whole branch.*** Those lines, for landing requests that name a dataset directly, and all later fixes had reviews of their own. The last review also read the whole branch once. It found [four small things](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/subagents/polish_review/), which are listed above or need an unusual landing request.

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after two expansions.</summary>

The first added switching between the forms (#11136) and the filter for searches. The second added landing requests that name a dataset directly. The last evaluation found one bug, which is fixed: of several requested datasets, only the first came back after a change of history. Left out: having the server add the chosen datasets, as for tool forms. That changes the API and needs #24219 first.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/scope_evaluation/). Run via claude-opus-5-6.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Every choice that can't be used is now handled the same way.</summary>

Before the review, a choice from another history was handled differently from a deleted one, and most of the remaining bugs came from that. Now both keep their value, show a message and block the run. Also done: messages go away with their reason. Left: three suggestions on naming and order that follow the code around them, and one on tool steps that only matters if the history changes faster than the server answers.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/thermo_nuclear_review/). Run via Claude Opus 5.6.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>The challenge found a bug in tool steps, which is fixed.</summary>

After the user switched a conditional in a tool step, the step showed a TypeError and kept its old options. 42 parts of the code were then broken on purpose, and the tests caught 40. The other two change nothing that a user can see. The main test file went from 42 tests to 34.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/test_challenges_debrief/). Run via claude-opus-5-6.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>One extra request, and only if a chosen dataset isn't on the first page.</summary>

The review found that an earlier version kept asking for more pages, also in tool forms. That was taken out. A slow loop for large selections in tool steps is fixed too: 1000 chosen datasets took 120 ms and now take 8. Filtering a history by ID reads the whole history on the server. For one dataset it took 17 ms in a history with 100,000, measured with SQLite in memory. Postgres wasn't measured.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/performance_challenges_debrief/). Run via Claude Opus 5.6.

</details>

### ✅ Second Frontier Model Review

<details><summary>11 findings in two runs: 6 fixed, 4 left with reasons, 1 wrong.</summary>

The fixed ones include a choice lost if the user switched forms while the form was reloading, and an optional input that ran without its lost dataset. Left, among others: **Simple Form** does nothing on servers that turn the simple form off, which was so before.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests and three refactorings come before the fix.</summary>

The 11 baseline tests pass on `release_26.1` too, so they show what doesn't change. The refactorings move the reading of requests, find chosen options by key, and share the code that loads more options between the two forms.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/baseline_refactor/). Run via claude-opus-5-6.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass.</summary>

- [x] What does the user see when it fails? The input says why the chosen dataset can't be used, for example "Dataset 1 has been deleted. Please choose another one.", and the workflow can't run until the user chooses again.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, most of them use the real form against a fake server and check what is shown and which datasets the workflow is run with.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit has only tests, and all 11 pass without the fix.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None: saved workflows and runs through the API are the same, and only the form for running a workflow changes.
- [x] Who hits this in practice and what is the evidence? Anyone who picks an older dataset in a busy history; two Galaxy developers reported the loss when switching forms in #11136, and the loss when the history changes was seen in a browser but has no user report.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, five; each leaves some choices lost, makes the form slow again, or needs an API change in a release branch.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_keeps_chosen_dataset_26_1/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Three new browser tests:** the run form with a switch to the expanded form and back, the run, a rerun and a deleted dataset; a tool step with a change of history; and a landing page. Without the fix, all three failed because the newest dataset was there. The landing test has since changed to the API's format, where 26.1 shows an error in the input.
- **Client unit tests** for both forms, tool steps, the lookup and the search.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Put 60 text files in a history and open a workflow with one dataset input.
2. Search for the fifth file in the input and choose it.
3. Upload another text file. The input keeps the fifth file. Without the fix, it shows the new one.
4. Open **Expanded workflow form** from the settings. The input still has the fifth file.
5. Delete the fifth file. The input says so, and **Run Workflow** is disabled.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
