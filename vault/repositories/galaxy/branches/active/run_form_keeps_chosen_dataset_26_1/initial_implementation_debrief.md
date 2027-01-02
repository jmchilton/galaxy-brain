# Initial implementation debrief

STATUS: READY for hardening.

## What it does

The workflow run form keeps a chosen dataset or collection when the history changes. Before it takes over new options, it looks up every chosen item that the options don't have, with one request for all of them, and adds the found ones to the list. This covers both run forms, several datasets, optional inputs, landing requests and reruns, and the tool steps of the expanded form.

| The chosen item | The input | Run |
| --- | --- | --- |
| is only too old for the first page, or hidden | keeps it | allowed |
| was converted to the format of the input | keeps the original | allowed |
| was deleted or discarded, failed, or doesn't fit the input | keeps the name and says why | blocked |
| isn't in the current history | is emptied and says why | blocked, unless the input is optional |

An input that started on its first option and wasn't touched isn't a choice. It follows the first option of a new history.

## How

- `chosenItems.ts`: `pinChosenItems` looks the items up and writes `pinned` (to be listed) and `missing` (not in the history) on the new inputs. It asks again if the choice changed during the request.
- `WorkflowRun.vue` and `WorkflowRunDefaultStep.vue` call it before they hand over new options. If the lookup fails, they keep the present options until the next change; when the form opens or the history was switched, the input is emptied with the reason.
- `FormData.vue`: a required input takes the first option only if it has no value and lost none.
- `utilities.js`: `validateInputs` refuses a chosen item that has become unusable.
- `model.js`: values that the server fills in are dropped, so they never look like choices.

## Before and after in a browser

The triage's script on `release_26.1` and on the branch, in a history with 60 datasets, plus four rows added here (history switch, collections in requests).

| What happened | Before | After |
| --- | --- | --- |
| Older dataset by search or scrolling, a job finishes | newest dataset | kept; the workflow ran on it |
| 48 datasets, the oldest chosen, five more arrive | newest | kept |
| Older list, a list is added | newest list | kept |
| Older dataset in an optional input | "Nothing selected" | kept |
| 4 datasets, 2 of them older | 2 left | all 4 |
| Landing request, dataset and list | newest | as requested |
| Rerun, dataset and list | newest, marked as changed | original, not marked |
| Expanded form, workflow input | newest | kept |
| Expanded form, tool step | can't be chosen | kept |
| Deleted | newest | name, message, blocked |
| Failed | newest | name, message, blocked |
| Hidden | newest | kept |
| Dropped from the history, then deleted | kept without a message | name, message, blocked |
| Converted by another job, run form | newest | original kept |
| Switch to another history, dataset chosen | newest of the new history | empty, message, blocked |
| Switch to another history, input untouched | newest of the new history | same |
| Tool form: older dataset, deleted dataset | kept | same |
| Tool form: older list (#24219), converted dataset | newest | same, out of scope |

## Tests

- 8 baseline tests in `WorkflowRunChosenData.test.ts`, which pass without the change, in their own commit.
- Vitest for both run forms, the tool step and the data input.
- Three browser tests (run form, tool step, landing page). On the old client all three fail because the newest dataset is there.

## Snapshot

```
created vault/repositories/galaxy/branches/active/run_form_keeps_chosen_dataset_26_1/differential-review/snapshots/20270102T062749Z-implementation-10dd02ce2ad7.json
  implementation @ 10dd02ce2ad7 vs origin/release_26.1 (merge-base 95e65deeee1c)
  first snapshot: 4 commits, 19 files, 44 hunks
```
