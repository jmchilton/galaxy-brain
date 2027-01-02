# Implementation debrief

**STATUS: READY.** The last scope evaluation keeps the scope, and no review left anything that blocks the branch.

Base `release_26.1` (`95e65deeee1`), head `0ef234cdc94`, 7 commits, pushed to John's fork. No PR, and the [prepared issue](../../../issues_incubator/incubating/run_form_chosen_dataset_replaced/index.md) isn't filed.

## What it does

The form for running a workflow replaced a chosen dataset with the newest one when the history changed, if the chosen one wasn't among the first 50 options. Nothing told the user, and the workflow ran on the wrong data.

**The form never swaps a choice now.** Before it takes over new options, it looks up each chosen item that the options lack.

| The chosen item | The field | The run |
| --- | --- | --- |
| is only too old for the first page, or hidden | keeps it | allowed |
| was converted to the format of the input | keeps the original | allowed |
| was deleted or discarded, failed, or doesn't fit the input | keeps the name and says why | blocked |
| isn't in the current history | looks empty and says why; the choice is back once its history is | blocked |

- **Where:** both run forms, datasets and collections, optional inputs, several datasets, tool steps of the expanded form, reruns, and landing requests in both of their formats.
- **Untouched inputs** still follow the first option of a new history.
- **Switching between the simple and the expanded form** keeps the values ([#11136](https://github.com/galaxyproject/galaxy/issues/11136)).
- **Search and scrolling** offer only collections that the input takes.

Only the client changes. Tool forms behave as before, with three small exceptions: several datasets that were set to **Unlinked** stay so when a form opens with them, a validation message goes away when its reason does, and a chosen dataset without the tag that its input asks for is kept.

## Questions for John

These follow the coordinator's decisions, or mine where marked. John hasn't confirmed any of them.

| Question | What the branch does |
| --- | --- |
| Is `release_26.1` the right base? | Yes: the oldest release with the bug, and it takes PRs |
| Deleted or failed while the form is open: keep the name and block? | Yes. This also holds for an untouched first option, as the user saw its name |
| An item of another history: should the field look empty? | Yes, with the reason. A review proposed to show "The chosen dataset" instead, which needs less code |
| Should an optional input that lost its item block the run too? (mine) | Yes, until the user picks another item or empties the input. Otherwise the workflow runs without data that was asked for |
| Should an input's tag be a condition? (mine) | No. It narrows the list, and a chosen dataset without the tag stays usable |
| One PR or two? | One branch with a commit per step. The [scope evaluation](scope_evaluation.md) lists ways to split it. The smallest useful fix is the [original scope](alts/original_scope.md) |

## Limits

- **Tool forms:** older collections are still lost ([#24219](https://github.com/galaxyproject/galaxy/issues/24219), which has its own branch), and so are datasets that another job converts. The second has no issue yet.
- **If the lookup fails** when the form opens, the field looks empty and says that the item isn't in this history. The next change of the history puts that right.
- **Edits in tool steps** don't go along to the simple form, which can't hold them.
- **A search that hardly finds anything that fits** stops after 10 pages. Scrolling again goes on.
- **Clicking the dataset that is already selected isn't a choice** for the form, as the select reports nothing then. If the user goes to another history afterwards, the input takes the newest dataset there, as an untouched one does.
- **After a switch of a conditional in a tool step,** the inputs of the new case get no new options, and choices in them aren't checked. So they can still hold a dataset of the old history. That was so before.
- **Column definitions of sample sheets** aren't compared, as the summary of a collection doesn't have them.
- **The new messages** aren't translated.

## Scope

Both allowed expansions were used.

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [form switch and search](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](earlier_drafts/2/scope_evaluation.md) | Expanded: [landing requests in the API's format](implementation_rescope_debrief_2.md) | [values requests only](alts/values_requests_only.md) |
| [Third](scope_evaluation.md) | As implemented. It found [one bug](scope_evaluation.md#the-bug-to-fix), which is fixed: of several requested datasets, only the first came back after a change of history | – |

## Merging

Trial merges of the final code, without running tests on the result. `release_26.1` merges cleanly. The others conflict:

| With | Conflicts besides those with plain `release_26.2` |
| --- | --- |
| `release_26.2` | `FormData.vue` (only an import), `utilities.js`, the form components in `Workflow/Run`, `navigation.yml`, `framework.py`, `test_workflow_run.py`; `WorkflowRunDefaultStep.test.js` is now a `.ts` file |
| `dev` | `FormSelect.vue`, `FormElement.vue`, more places in `FormData.vue` |
| `run_form_repeated_datasets_26_2` | two more places in `FormData.vue`, `test_workflow_landing.py` |
| `fetch_import_failures_26_2` | three more places in `FormData.vue`. `services/invocations.py` too, but because of 26.1, not of this branch |
| `issue_24219_pin_offpage_collections_26.1` | only `basic.py`, which this branch doesn't touch |

How to combine them:

- **`WorkflowRunForm.vue`, `WorkflowRunInputStep.vue`, `WorkflowRunDefaultStep.vue`:** 26.2 rewrote them with `<script setup>`. Take 26.2's file and add by hand:
  - in the first two, the `value-origin` event; in the first also the workflow parameters in `update:inputValues`, and `data-description` on the button;
  - in the second, `loadHistoryOptions` in place of its own code;
  - in the third, the lookup in `onUpdate`, with `pinned`, `missing` and `options_meta`.
- **`utilities.js`, `navigation.yml`, and the Python files:** keep both sides.
- **`WorkflowRun.vue`:** keep both imports, with `WorkflowMissingToolsError`.
- **`WorkflowRunFormSimple.vue`:** keep both events.
- **`WorkflowRunDefaultStep.test.js`:** move the new tests to `WorkflowRunDefaultStep.test.ts`, which replaced it.
- **`FormData.vue`:** take the `lodash` import, but not `BAlert`, which 26.2 no longer uses. Keep `selectedOptions`, `lostValues` and `defaultOption`, and give `FormSelect` `:default-to-first-option="false"`. Then `defaultOption` also has to return nothing for the other branch's reason not to take the first option:
  - `run_form_repeated_datasets_26_2`: if `!props.defaultToFirstOption`
  - `fetch_import_failures_26_2`: if `awaitingSelection.value`. Choosing sets both `valueOrigin` and `awaitingSelection`.
  - `dev`: if `acceptsEmpty.value`, instead of `props.optional`. Keep `defaultLocation` and `acceptsEmpty`, also in the select's `:optional`; both are inside the conflicts.
- **On `dev`:** `modelValue` instead of `value`, and `update:modelValue` instead of `input`, also in the tests. ***Git merges some of these lines without a conflict:*** `props.value` in `currentLinked`, `selectedOptions`, `lostValues` and `onMounted`, and `$emit("input", …)` in `refreshValue`. In `FormElement.vue`, add `getUnavailableMessage` to the alerts, without `linkify`.

## Found on the way, not in this branch

- The **Simple Form** button does nothing on servers that turn the simple form off.
- One failed reload closes the run form until the page is opened again.
- The lookup by ID reads the whole history on the server. An index would make it faster; for one dataset it takes 17 ms in a history with 100,000.
- The form accepts an element of a collection that is dropped on a workflow input, but the server refuses it.

## Checks

| | Result |
| --- | --- |
| Client tests (`Workflow`, `Form`, `Tool`, `Landing`) | 792 pass |
| Baseline tests on the code of `release_26.1` | 11 of 11 pass, so they describe what didn't change |
| New browser tests | 3 pass with Playwright and with Selenium, with CI's strict check. So do 3 existing tests of the same forms. Without the fix, all 3 failed with Playwright because the newest dataset was there; the landing test named its dataset in the form's format then |
| The other browser tests of these files and of reruns | 14 more passed with Playwright, on an earlier version of the branch. 1 failed (`test_execution_with_rules`), as this machine's tool list lacks `random_lines1` |
| The triage's browser check, before and after | All rows of the issue for the run form are fixed. Tool forms are as before |
| Types, eslint, prettier, black, isort, ruff | Clean. `mypy` only reports old lines in `framework.py` |
| Deliberate breaks | 40 of 42 caught. The other two change nothing that a user can see. Done before the second expansion |
| Codex | 8 findings on the first expansion, 4 fixed and 4 left with [reasons](codex_review.md). 3 on the second, 2 fixed and 1 wrong |
| CI | See the [polish debrief](polish_debrief.md#checks) |

The second expansion is about 50 lines. The reviews of it looked at these lines only, and the separate steps on tests, structure and performance weren't repeated for the whole branch. The [review during the polish](subagents/polish_review.md) covers all code that changed after those steps.

## Snapshot

```
    changed 2a1fcb1ba054 Baseline tests for data inputs of the workflow run form (1 differing hunk)
    changed 31dae36e3425 Extract getRequestedValue from the simple workflow run form (2 differing hunks)
    new     93e61e19b9c5 Find the chosen options of a data input by key
    new     de315b5de322 Share the loading of more options between the workflow run forms
    new     d1d61c3d3d17 Keep the chosen dataset when the workflow run form reloads its options
    new     cdc87e982c75 Browser tests for older datasets in the workflow run form
```
