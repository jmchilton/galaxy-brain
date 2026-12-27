Implement 🎯 #20900 - reject an invalid workflow run request when it is submitted, before Galaxy creates a history or copies an input.

**Requests `dev` already rejects, but only after creating histories.** Each row is one API request that asks for a new history:

| Request | `dev` | This PR |
| --- | --- | --- |
| Batch of 2 where only the second value fails the input's regex | 400, **2 empty histories left** | 400, nothing left |
| Two values without `batch: true` | 400, **2 empty histories left** | 400, nothing left |
| One value that fails the input's regex | 400, **1 left** | 400, nothing left |
| Invalid step parameter | 400, **1 left** | 400, nothing left |
| Replacement parameter that isn't a string | 400, **1 left** | 400, nothing left |
| Sample sheet rows on a plain `list` | 400, **1 left** | 400, nothing left |
| Unknown landing request | 404, **1 left** | 404, nothing left |

**Requests `dev` accepts, and what happens to them.** Each workflow passes the input to one tool:

| Input ← value sent | `dev` | This PR |
| --- | --- | --- |
| integer ← `"abc"` or `5.5` | 200, the job errors | 400 `p: an integer is required, got 'abc'` |
| text with restrictions ← a value not listed | 200, the job errors | 400 `p: an invalid option ('c') was selected (valid options: …)` |
| color ← `"#12345"` | 200, the job errors | 400 `p: a color in the format #RRGGBB or a color name is required` |
| boolean ← `"maybe"` | 200, runs as if it were `false` | 400 `p: a boolean is required, got 'maybe'` |
| dataset ← a deleted dataset | 200, the job is paused | 400 `p: the selected dataset has been deleted` |
| `paired` collection ← a dataset | 200, then `'HistoryDatasetAssociation' object has no attribute 'collection'` | 400 `p: a dataset collection is required but a dataset was supplied` |
| `paired` collection ← a `list` | 200, the job errors | 400 `p: collection type 'list' cannot be used for an input of collection type 'paired'` |
| text ← `5` | 200, **runs** | 400 `p: a string is required, got 5` |

***A number sent for a text input runs today and will now get a 400. That is deliberate: the declared type becomes the contract, and in a `planemo` job file the fix is to quote the value (`"5"`).*** It is the example given in #20900. That comment links an error, but on current `dev` the request runs. The checks would reject none of the inputs in the test files of all 136 IWC workflows. Risks lists the other requests that change this way.

***This is mainly for requests sent straight to the API, such as by `planemo run` or a script. The run form already does most of these checks, and it still reruns old invocations and opens landing links that hold a number for a text input.***

***Only what is sent for the workflow's own inputs is checked.*** Misspelled input names, wrong dataset formats, deleted library datasets and options that an input takes from a connected tool still get through. Mapping over still works: a `list:list` given to a `list` input is accepted.

***"Nothing left" covers validation only.*** Once a request passes, a URL that can't be fetched or a failure while queuing the invocation can still leave a history, as before.

<details><summary>How it works</summary>

`build_workflow_run_configs` used to create a history, copy inputs into it and validate, one batch entry at a time. It now makes two passes:

1. **Check everything.** Replacement and resource parameters once, then parameter values, data inputs and step state for every batch entry.
2. **Then act.** Create the histories, copy or dereference the inputs, and build the run configs.

The landing request is looked up, with its ownership check, before either pass.

The commits, in order:

- Baseline tests that also pass on `dev`.
- Two refactors with no behavior change.
- The two-pass change with the value and input checks.
- The landing check.
- Untyped collection inputs staying untyped.
- The collection type check, which uses the same `HistoryQuery` matching as the run form.
- Converting recorded and landing request values, so that reruns and landing links pass the checks.

</details>

<details><summary>Untyped collection inputs no longer become <code>list</code></summary>

A gxformat2 `type: collection` input, or a `.ga` step with no `collection_type`, was silently saved as `list`. Checking types against that would have rejected good requests, so a missing type now stays missing and accepts any collection. New collection inputs added in the editor still start as `list`.

</details>

<details><summary>Three existing tests change their workflow</summary>

`test_metadata_copied_to_copied_outputs` and `test_run_workflow_from_url_with_implicit_conversion_on_collection` declared a collection input and gave it a single dataset. Both now declare a `data` input. What they assert is unchanged.

The second case of the framework workflow test `nested_over_list_paired_or_unpaired` sent a `list:list:paired` to an input declared `list:list`. It now has its own workflow, which declares `list:list:paired`. Its data and assertions are unchanged.

</details>

## Risks

This is a one-way door for the API: some requests that `dev` accepts now get a 400, and a few of those run successfully today.

<details><summary>Risk Details</summary>

Requests that can succeed on `dev` and are now rejected:

- A number or boolean for a text input.
- `"yes"`, `"on"` or `1` for a boolean input. Only `true` and `false`, as booleans or strings, are accepted.
- A value outside a text input's restrictions, if the tool happens to accept it.
- A dataset for a collection input, if the tool happens to accept it.
- A collection that neither matches the declared type nor can be mapped over it, such as a `paired` for a `list` feeding a tool that takes single datasets.
- A collection sent to an input that was imported without a type and already saved as `list`. Choosing "Any collection type" in the editor fixes it, and so does importing the original file again.
- A list that mixes values and labels for a restricted text input that takes several. All values or all labels work.
- A private landing request that is unclaimed (409), or one claimed by someone else (403).

Rerunning an old invocation keeps working when its recorded value can be converted. `/api/invocations/{id}/request`, which both the run form and API clients use to rerun, now returns a number recorded for a text input as text, and `"yes"` or `1` recorded for a boolean as `true`. That is what the tools got the first time. The run form converts the values in a landing request the same way.

These reruns now get a 400:

- From the form or the API: a recorded value that can't be converted, such as one outside the input's restrictions, or `5.5` for an integer. It has to be corrected in the form.
- From the API only: a deleted dataset or collection, a dataset for a collection input, or a collection of the wrong type. The form already replaces these with a valid item and marks the input as changed.

28 kinds of invocation were recorded on `dev` and rerun on this branch, all through the API and 14 through the form as well.

To look for false rejections, the checks were run over the inputs in the test files of all 136 IWC workflows (at `dd51e500`): 157 collections, 615 parameter values and 60 restricted values. None would be rejected. Every collection input there has a type, so this says nothing about inputs saved as `list` by default.

Step state is now computed once to check it and again to run it. A batch that only varies datasets shares one check, but a single invocation, or a batch over step parameters, computes it twice as often as `dev`. Measured in November for one invocation of a 50 step workflow into a new history, that was about 50 more queries (121 to 171). With an existing history the query count was the same.

</details>

<details><summary>Risk Review Advice</summary>

The main thing to decide is how strict the value checks should be: `validate_input_value` in `lib/galaxy/workflow/modules.py` and `WORKFLOW_PARAMETER_VALUE_TYPE_CHECKS` in `lib/galaxy/workflow/workflow_parameter_input_definitions.py`. Loosening a check later is easy. Tightening one later breaks clients again.

In `lib/galaxy/workflow/run_request.py`, compare `_add_data_input_to_history` with the block it replaces. Copying, tags, `no_add_to_history` and the quota charge for copied datasets should all be unchanged.

</details>

## Context

Builds on 🔀 #24169, 🔀 #24171, 🔀 #24197, 🔀 #24202, 🔀 #24203, 🔀 #24209, 🔀 #24265 and 🔀 #24671, which were split out of this work and are merged. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Modest expansion recommended: check URL inputs and collection types too. Both were added.</summary>

The report advised against checking an input declared `list`, because a missing type was also saved as `list`. That was fixed afterwards, so every declared type is checked.

Left out as possible follow-ups:

- working out per batch entry whether its URLs need materializing, which the report recommended (`dev` carries the flag over to later entries)
- replacing the commit after each new history, which would avoid computing step state twice
- rejecting input names that match no workflow input

Considered and declined: rejecting collections for dataset inputs, which would break mapping over them, and enforcing input formats.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/scope_evaluation/). Run via Claude Opus at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Structurally sound; seven cleanups made, with no change in behavior.</summary>

The value type checks moved next to the other per-type tables, one function now resolves the target history, and the lookup and access checks for data inputs became one helper.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/thermo_nuclear_review/). Run via Claude Opus at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Six tests strengthened, duplicates dropped, and a batch test added.</summary>

The new behavior tests were run against `dev`'s code and failed there at their own status, message or no-history assertions, while the baseline tests passed. That run was in November. For tests added since, the same kinds of request were sent to `dev` on 2026-12-26, which gave the tables above.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/test_challenges_debrief/). Run via Claude Opus at high effort.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>Fixed step state being computed twice for every entry of a dataset batch; a single invocation still computes it twice.</summary>

A batch of 25 datasets went from 50 computations back to 26, against 25 on `dev`. A single invocation takes 2 against 1, and a batch over step parameters takes 2 for each entry.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/performance_challenges_debrief/). Run via Claude Opus at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two findings: one fixed right away, the other after a decision on two existing tests.</summary>

Invalid sample sheet metadata was only noticed after a history existed, and a dataset URL given to a collection input skipped the check that a dataset id got.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/codex_review/). Run via gpt-6-sol at medium effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Two refactors with no behavior change come first.</summary>

Two renames that make existing helpers public, and helpers extracted from `build_workflow_run_configs`.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/baseline_refactor/). Run via Claude Opus at high effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All items pass.</summary>

**General**

- [x] What does the user see when it fails? A 400 naming the input, such as `parameter: an integer is required, got 'abc'`, which the run form shows as "Workflow submission failed: …"; no history or invocation is created.
  <details>

  `err_msg` starts with the input's label, or its position if it has none:

  - Wrong type: `parameter: a string is required, got 5` (or `an integer`, `a float`, `a boolean`)
  - Color: `parameter: a color in the format #RRGGBB or a color name is required`
  - Restrictions: `parameter: an invalid option ('c') was selected (valid options: …)`
  - Dataset for a collection input: `input1: a dataset collection is required but a dataset was supplied`
  - Collection type: `input1: collection type 'paired' cannot be used for an input of collection type 'list'`
  - Deleted input: `input1: the selected dataset has been deleted` or `input2: the selected dataset collection has been deleted`

  A bad `landing_uuid`:

  - Unknown (404): `Workflow landing request … not found`
  - Unclaimed (409): `Private request must be claimed before use`
  - Claimed by someone else (403): `You don't have proper permissions to perform the requested operation`

  Not every rejection names the input. An invalid step parameter still says only `Error computing workflow step runtime state`, as on `dev`.

  The same requests, each asking for a new history, were sent to servers running `dev` and this branch. Every request this branch rejected left no history and no invocation. On `dev`, each left a history, or two for a batch of two.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check behavior.
  <details>

  The API tests assert the status, usually the message, and in most rejection cases that no invocation or no history exists. The Python unit tests check the saved, exported and output collection type of an untyped input, and the outputs the editor is given for a step mapped over one.

  No test checks that a collection input newly inserted in the editor still starts as `list`.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes.
  <details>

  The first commit only adds tests: 5 tests, 8 cases. No later commit changes them. They cover convertible values (`"5"`, `5.0`, `"0.5"`, `"true"`), free text with suggestions, an empty optional integer, per-value validation of multiple text, and `list:list` given to a `list` input. `dev` accepts or rejects each one the way the tests expect.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

**Workflow-related**

- [x] Which existing workflows change behavior (if any)? Saved workflows still run with valid inputs, but some requests `dev` accepted now get an error, including some that ran successfully, and a restriction's label is now recorded as its value.
  <details>

  **Could run successfully on `dev`, now rejected (400 unless noted)**

  - A number or boolean for a text input. A list for a text input that takes one value.
  - `"yes"`, `"on"` or `1` for a boolean input. Only `true`/`false`, as booleans or strings, are accepted.
  - A value outside a text input's restrictions.
  - A dataset, by id or URL, for a collection input. Two existing tests did this and passed, so their input is now declared as `data`: `test_run_workflow_from_url_with_implicit_conversion_on_collection` and `test_metadata_copied_to_copied_outputs`.
  - A collection that neither matches the declared type nor can be mapped over it, such as `paired` for `list`. `list:list` for `list` still works.
  - A `landing_uuid` for a private request that is unclaimed (409), or one claimed by another user (403).

  **Accepted on `dev`, but wrong or likely to fail later, now a 400**

  - Text that isn't a number, `"5.0"`, `5.5`, `true` or an empty string for a required integer. The same for a float, except that decimals are fine.
  - `[5.5]` for a multiple integer input, which was recorded as `[5]`.
  - An unrecognized value for a boolean, such as `"maybe"`, or an empty one for a required boolean. Both were read as false.
  - A malformed color, such as `#12345`. Any plain word or hex digits still pass.
  - A deleted dataset or collection. Jobs that use a deleted dataset are paused or failed. A deleted collection whose datasets still exist may have worked.

  **Still accepted, but recorded differently**

  - The label of a text input's restriction, such as `Option A` for the value `a`. `dev` recorded the label and passed that on; it is now recorded as `a`.

  **Collection inputs with no type**

  - `dev` saved these as `list`. New imports keep them untyped, so they accept any collection.
  - Workflows already saved that way stay `list`, and that is now enforced: a `paired` collection sent through the API worked and now gets a 400. Choosing "Any collection type" in the editor or importing the original file again fixes it.
  - The saved `list` can't be told apart from one the author chose.

  Inputs inside subworkflows and deleted library datasets aren't checked at submission, as on `dev`.

  </details>
- [x] Who hits this in practice and what is the evidence? Anyone invoking through the API or `planemo run`; #20900 links a Sentry event where a text parameter received an integer through `planemo run`.
  <details>

  That is the only reported case. The collection, deleted-input, color and landing checks have no user report behind them.

  To look for false rejections, the type, restriction and collection checks were run over the test inputs of the 136 IWC workflows (at `dd51e500`): 157 collections, 615 parameter values and 60 restricted values. None would be rejected. All 126 collection inputs there have an explicit type, so this says nothing about inputs saved as `list` by default.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: checking values without reordering the request handling, converting values instead of rejecting them, and relying on the existing parameter classes alone.
  <details>

  - **Only add the value checks.** Smaller, but a rejected request, or a bad later entry in a batch, would still leave a history behind.
  - **Convert an integer given to a text input.** Friendlier to `planemo` job files, but it hides the client's mistake, and the issue asks to catch these early.
  - **Use only the existing parameter classes.** They are too lenient: the integer parameter turns `5.5` into `5` and `true` into `1`, and the boolean one reads any unknown string as false. They are still used for restrictions, colors and validators. The new number check shares `numeric_default_changes_when_parsed` with the check on saved defaults.
  - **Skip the collection check for `list`**, since a saved `list` may be a default. That would leave most typed inputs unchecked, so missing types are now kept as missing.

  Collection matching reuses the run form's `HistoryQuery`.

  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/issue_20900_invocation_validation/pr_checklist/). Run via claude-opus-5-6 at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

- `lib/galaxy_test/api/test_workflows.py`: one test per kind of rejection. The `*_creates_no_history` ones also check that no history with the requested name exists.
- `lib/galaxy_test/api/test_landing.py`: unknown, unclaimed and someone else's landing requests.
- `test/unit/workflows/test_modules.py`: untyped collection inputs, saved and as shown in the editor.
- `test/unit/workflows/test_invocation_request.py`: values recorded by older invocations are exported as ones the checks accept.
- `requestState.test.ts`, `WorkflowRunFormSimple.test.ts` and `test_workflow_landing.py`: a landing request with a number for a text input.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
