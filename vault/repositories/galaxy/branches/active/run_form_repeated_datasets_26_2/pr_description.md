Fix the workflow run form putting the newest dataset into several inputs at once - inputs that would start on the same dataset now stay empty and ask for a choice, unless only one of them takes it without a conversion.

A workflow that needs two tables, `results` and `counts`, started with the same table in both. Each input had a green tick, and the workflow could run:

| Before | Now |
| --- | --- |
| ![Both inputs hold 1: counts.tabular, each with a tick](screenshots/before_simple.png) | ![Both inputs are empty and say why, and Run Workflow is disabled](screenshots/workflow_run_repeated_dataset_simple.png) |

The form was open during the uploads here, so without the fix both inputs kept the first table. If it is opened afterwards, both start on the newest one.

Nothing warns about the mistake later either. In a real workflow, all 8 jobs finished and the report showed a [believable heatmap of the wrong numbers](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-explore-2/screenshots/both-inputs-as-filled.webp): its columns are logFC, AveExpr and t instead of samples. At least 21 of the 136 [IWC](https://github.com/galaxyproject/iwc) workflows have two or more required inputs that can start on the same dataset or collection, such as forward and reverse reads.

| Newest item in the history | Required inputs | Before | Now |
| --- | --- | --- | --- |
| A table | two tables | ❌ the same table in both | ✅ both empty, with a note |
| A list | two lists | ❌ the same list in both | ✅ both empty, with a note |
| A FASTA file | a genome (FASTA) and a table | ❌ the FASTA file in both | ✅ the genome keeps it, the table is empty, with a note |
| Any | one input, or inputs that start on different items | ✅ filled | ✅ filled, as before |

***One input keeps the dataset only if all the others would have to convert it.*** In the third row, Galaxy can convert FASTA to a table, so the table input accepts the file too. But only the genome input takes it as it is, so that is very likely where it belongs. Without this exception, uploading the genome last would empty the genome input as well. If two inputs take the file as it is, the form can't tell which one it is for, and both stay empty. For collections, mapping over counts like a conversion.

***Workflows with one data input start as before.***

***The form doesn't try the next dataset instead,*** because a wrong guess looks the same as a right one.

This works in the simple and in the expanded run form. The simple form is also tested with datasets that arrive while it is open.

***Only the form's own choices change.*** Users can still choose the same dataset twice, and some workflows need that. It now takes two choices.

***A dataset can still end up in two inputs without a note*** if a landing request or the user puts it into one input and the form starts another one on it. That was so before.

***Tool forms stay as they are,*** and so do tool steps in the expanded run form.

<details><summary>How it works, and what happens on a rerun</summary>

- **The server decides,** because it sees all inputs when it builds the run form. It compares what the required dataset and collection inputs would start on. For those that stay empty, it sends no value and `default_to_first_option: false`, as #25255 does for text inputs. `FormData` now respects that. Before, it chose the first option by itself.
- **An input that accepts any format** takes every dataset as it is. Next to a genome input, a new FASTA file therefore empties both.
- **Options that need a conversion** now carry `implicit_conversion: true`, so that the server can tell.
- **A rerun in the simple form** still has all the datasets of the first run. The expanded form ignores them (#24176), so there the same rule applies as in a new run.
- **Sometimes an input stays empty without need,** for example with some tag filters. That costs one choice.

</details>

## Merge Forward Advice

This will conflict with `dev` in five files. The conflicts are mechanical, but keeping both sides isn't enough in four of them.

<details><summary>Advice for the merge</summary>

- **`FormData.vue`:** the condition for choosing the first option needs both `!acceptsEmpty.value` from `dev` and `props.defaultToFirstOption` from here. `FormSelect` gets both props. In the defaults, keep `modelValue` and drop `value`.
- **`FormElement.vue`:** keep `isRequired` from `dev`, which also looks at the default file. Drop the import of `linkify`, which `dev` doesn't use here any more.
- **`FormElement.test.js` and `FormData.test.ts`:** the new tests have to use `modelValue` instead of `value`, and the one in `FormData.test.ts` `update:modelValue` instead of `input`.
- **`managers/workflows.py`:** keep the imports of both sides.
- **Inputs with a default file** (#24986, only in `dev`) start without a dataset, so this rule doesn't touch them.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). It changes what the run form starts with, not how workflows run or are stored.

<details><summary>Risk Details</summary>

- **One more choice** for users whose newest dataset was right for one of the inputs.
- **Two small changes in API answers:** the run form's data (`style=run`) has no value and `default_to_first_option: false` for the inputs that stay empty, and options that need a conversion have the new key `implicit_conversion`. Tool forms get the key too and ignore it.

</details>

## Context

Builds on 🔀 #25255, which stopped required text inputs with a list of choices from starting on the first one. Related to 🎯 #11136, where the expanded form resets chosen inputs to these automatic ones. Alternative kept on 🌿[run_form_repeated_datasets_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/run_form_repeated_datasets_26_2_alt_original_scope) - without the note, and without the exception for an input that takes the dataset as it is. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one expansion.</summary>

The expansion added the note and the exception for an input that takes the dataset as it is. Left out: a note for every dataset that is in two inputs, however it got there. That would be a new feature for `dev`.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/scope_evaluation/). Run via Opus.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The structure is right, and its four suggestions are in the branch.</summary>

The main one: the entry of a matched dataset was built in two places, and only one of them marked conversions. Now one function does both. The rule is also easier to read, because the code names the input that keeps the dataset.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/thermo_nuclear_review/). Run via Opus.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>All tests stay, and one case was added.</summary>

The API test now also covers a list that only fits after a conversion. The browser tests cover the simple form, the expanded form, a rerun and a landing request.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/test_challenges_debrief/). Run via Opus.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>No new queries or requests, and no noticeable work.</summary>

Comparing 200 inputs takes 0.08 ms. The new key adds 29 bytes to each option that needs a conversion.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/performance_challenges_debrief/). Run via Opus.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two rare cases where an input stays empty without need.</summary>

No wrong dataset is used in either case, so nothing was changed.

- **Tag filters:** the server and the form compare tags in different ways. The form can skip a dataset that the server still counts.
- **Landing requests:** one that names a FASTA file for a table input doesn't find it if the file was converted before. The form offers only the converted dataset.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>One small refactoring comes before the fix.</summary>

The entry of a matched dataset is built in one place. The baseline test comes first, and the new key for conversions has its own commit.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/baseline_refactor/). Run via Opus.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass.</summary>

- [x] What does the user see when it fails? An empty, required input with a note that says why, and the workflow can't be run until a dataset is chosen.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the text a user sees and the options the server sends.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `6738a45b282` has only a test and comes first.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? Only the run form changes, for workflows with two or more required inputs that would start on the same dataset or collection.
- [x] Who hits this in practice and what is the evidence? Anyone who runs such a workflow from the form and overlooks an input; we saw it in real runs, but found no user report of it.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, five; each one guesses, still lets a wrong run start, takes away useful defaults, or doesn't say why an input is empty.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/run_form_repeated_datasets_26_2/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Make a workflow with two required dataset inputs, both with the format `tabular`.
2. Upload two tabular files and open the workflow with **Run**. Both inputs are empty and say why, and **Run Workflow** is disabled. Without the fix, both hold the second file.
3. Choose a file for each input. The notes disappear, and the workflow can run.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
