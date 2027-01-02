Acted on the six medium findings and most of the rest: the lookup now reports `missing` items, so an item of another history is emptied in every case, also in tool steps and after drag and drop. Lists with a wrong datatype and items that the server refuses are flagged, several datasets are emptied together, and a failed lookup no longer closes the form or leaves it on the old history.

Not acted on:

- **A deleted or failed default blocks an untouched input.** The user sees its name in the form and may have accepted it, so swapping it would be the silent swap again.
- **One shared function for the option shape.** The two older copies belong to the paging code, and 26.2 has other versions of them.
- **Messages in `chosenItems.ts` aren't localized.** They contain the item number, and `localize` has no placeholders.
- **Column definitions of sample sheets** aren't compared. The summary doesn't have them; a comment says so.

<details><summary>Full review</summary>

Run via claude-opus-5-6 at unknown effort.

# Normal review: run_form_keeps_chosen_dataset_26_1

Reviewed commit `e3d8a005157` ("wip") against `origin/release_26.1`, by reading only. Nothing was run, so every scenario below is traced through the code, not seen in a browser. Paths are relative to `client/src/components/` unless they start with `lib/`.

**Verdict:** the main path is right. Looking up the choice before the form gets new options, and repeating the lookup until no value is unknown, closes the race from the issue. No case was found where a chosen item is swapped for another one. The gaps are in the other promises: items from another history, items that don't fit, and blocking the run.

## Medium

### 1. A dragged or browsed item from another history stays chosen after a history switch

`Form/Elements/FormData/FormData.vue:233-244` (`lostValues`)

- **Scenario:** in history A, drag a dataset that isn't among the loaded options into an input of the simple form. `normalizeOption` stores it in `keepOptions`. Switch to history B. The component survives the reload, so `keepOptions` still has the item. The lookup in B doesn't find it, but `!kept.has(key)` means it isn't counted as lost, and `formattedOptions` puts it back in the list.
- **Result:** the input shows A's dataset with a green tick and no message, and the run in B uses it. The same dataset chosen from the dropdown is emptied with a reason.
- **Fix:** let the lookup say which `hda`/`hdca` values it didn't find (see finding 7), and drop those from `keepOptions`. Items that can't be looked up (`dce`, `ldda`) can stay as they are. A plain "not listed" test isn't enough, because a freshly dropped item isn't listed until the next reload.

### 2. Tool steps in the expanded form keep datasets from another history

`Workflow/Run/WorkflowRunDefaultStep.vue:146-165`, `FormData.vue:1169-1188`

- **Scenario:** a tool step has an open dataset input. Switch to history B. `getTool` sends the old value, and the server answers with an `options.hda` entry with `keep: true`, named "(not in current history) ..." (`_carry_unresolved_inputs` in `lib/galaxy/tools/parameters/basic.py`). `findListedOption` accepts that entry, so the value isn't lost.
- **Result:** the old dataset stays, without an alert, and the run isn't blocked. This also happens if the user never touched the input, while workflow inputs follow the first option of B. Collections in the same step are emptied, since the server doesn't carry those.
- The server part isn't new, but it differs from the intended behaviour and from the inputs next to it.
- **Same cause, non-fitting datasets:** a tool response has no `acceptable_extensions`, so `matchInput` accepts every dataset. If the chosen dataset no longer matches (its datatype was changed, or a dbkey filter now excludes it), the server marks it with `keep`, but the lookup pins it as usable.
- **Fix:** `findUnlistedValues` already knows that `keep` marks an unusable item. Use that after the lookup: not found means lost; found, visible and not deleted or failed means "doesn't fit this input".

### 3. A collection with the wrong datatype is accepted without a message

`Workflow/Run/chosenItems.ts:108-113`

- **Scenario:** a collection input is restricted to `bam`. A landing request names a list of `txt` files. The server leaves it out of the options (`SummaryDatasetCollectionMatcher.hdca_match` checks the extensions). `matchInput` compares only `collection_type`, so the list is pinned as usable.
- **Result:** no message, and the run starts with the wrong data. `lib/galaxy/workflow/run_request.py` doesn't check extensions either. Before this branch the form would have taken another list, so this is a new way to start a wrong run.
- **Fix:** the response has `acceptable_extensions` for collection inputs too, and the collection summary has `elements_datatypes`. Require every element datatype to be acceptable, unless elements are still unfinished.
- The server also checks `column_definitions` for sample sheets. The summary doesn't contain them, so that mismatch can't be seen here. Either accept this and say so in a comment, or fetch them.

### 4. If only some of several datasets are lost, the run isn't blocked

`FormData.vue:1211-1221`

- **Scenario:** a landing request names datasets 1 and 2 of this history and one from another history. `onMounted` submits the two that match and sets `awaitingSelection`. The alert is shown, but the value is valid, and `validateInputs` only looks at `pinned[].unavailable`.
- **Result:** **Run Workflow** is enabled and runs on two of three datasets. "Dropped without blocking" is one of the rows in the issue's table.
- **Fix:** if anything is lost, submit `null`, so that the input is emptied as intended and a required input blocks. Or keep the rest and make the lost state part of the validation.
- An optional input that lost its item shows the message but can be run. That fits "emptied with a reason", but it should be a decision, and it has no test.

### 5. A failed lookup can close the form for good, or leave it on the old history

`Workflow/Run/WorkflowRun.vue:143-152`

- **First load:** with a landing request or rerun of an older dataset, one failed contents request is rethrown and sets `workflowError`. The page then says "Workflow cannot be executed". Nothing resets `workflowError`, so later successful loads don't bring the form back. A malformed ID in a landing request does this every time, because `type_id-in` decodes all IDs of the request. Before this branch the form opened.
- **After a history switch:** the function returns and keeps the old model. The form then shows history A's options while the user is in B, and submits with `history_id: props.model.historyId`, which is A.
- **Fix:** clear `workflowError` after a successful load. Keep the present model only if `incomingModel.historyId` is the same. Otherwise show the new options and treat the missing items as lost.
- The tool step handles the same failure differently: `WorkflowRunDefaultStep.vue:163` shows a red message that is never cleared, even after the next reload works.

### 6. The first browser test doesn't pick a unique dataset

`lib/galaxy_test/selenium/test_workflow_run.py:846-855`

- `older` is created without a name, like the 51 datasets after it, so they all get the same name. `select_set_value(..., older["name"])` can't single out dataset 1, but the test then expects the label to start with `1: `.
- **Fix:** name it "older dataset", as the second test does. Check this against the current browser run.

## Design

### 7. `FormData` guesses what the lookup already knows

`FormData.vue:179-260, 1169-1218`

`pinChosenItems` knows exactly which items aren't in the history, but it only leaves them out. `FormData` then works it out again from `flavor`, `keepOptions`, `defaultItem`, the page and the pinned options. Findings 1 and 2 are both cases where that guess is wrong.

- **Suggestion:** have `pinChosenItems` report the missing items on the input, next to `pinned`. `lostValues` then becomes "values that are reported missing", plus sources the input doesn't offer. It no longer needs the `keepOptions` scan or the line that reads `formattedOptions` for its side effect.
- **`defaultItem` is still needed.** Nobody else can tell a default from a choice. `awaitingSelection` is also needed, since the value is gone once the input is emptied.
- **`default-to-first-option` can be a constant `false`** (line 1308). `currentValue` already supplies the first option for a required input, so the default in `FormSelect` only acts when the choice was lost. That happens today: the child mounts before `awaitingSelection` is set, so `FormSelect` first submits the first option and `FormData` then replaces it with `null`. The end state is right, but the order is fragile, and a tool step can send an extra request with the wrong dataset.

## Low

- **An untouched input can block the run.** `getChosenItems` in `WorkflowRun.vue` includes defaults. If the default dataset is deleted or fails, the user is told to choose another one, though they never chose. On a history switch the same input follows the first option. It's safe, but inconsistent.
- **Wrong comment.** `FormData.vue:231` says that in tool forms the server lists every item it was sent. It doesn't for collections (#24219). The `flavor` check is right, the reason isn't.
- **Third copy of the option shape.** `toPinnedOption` joins `shapeContentsRow` in `WorkflowRunFormSimple.vue` and `_shapeContentsRow` in `WorkflowRunInputStep.vue`. One shared function in `chosenItems.ts` or `services.js` would do.
- **Messages.** The reasons in `chosenItems.ts` aren't localized, while the ones in `FormData.vue` are.

## Tests

- **These pass without the fix:** "starts on the newest dataset and keeps it while the input offers it", "keeps a chosen dataset while the input offers it", "starts on the newest dataset again if the user switches histories without having chosen", and "doesn't keep a collection that only the server's initial value names". They are useful guards against an over-eager fix, but don't show that the bug is fixed.
- **No test covers:** findings 1 to 5, an older load that finishes after a newer one (`load < shownLoad`), a deleted or failed collection, and a tool step with a deleted dataset or after a history switch.
- No existing test was weakened.

## Checked, no problem found

- **Races:** a choice made during a lookup is included, because the values are read again after each answer and once more right before pinning. Older loads can't replace newer ones.
- **Initial values from the server:** `model.js` clears only `{values: [...]}` of data inputs. Collapsed cards use `v-show`, so `FormData` is mounted and sets its default there too. URL values aren't touched.
- **Tool forms and the workflow editor:** they set no `flavor`, so nothing counts as lost. The server never sends `unavailable`, so `validateInputs` doesn't block tool forms. Pinned datasets there have `keep: true` and keep their place in the list. One small change: a pinned item without the input's tag is no longer dropped from a multiple selection when the form opens.
- **`FormSelect` and `FormElement`:** the new prop defaults to the old behaviour. Removing duplicate alerts is harmless.
- **Dataset extensions:** `acceptable_extensions` includes subtypes and sources of implicit conversion, so a converted or convertible dataset stays valid. Unfinished datasets aren't judged by extension.
- **States:** the client list matches `Dataset.valid_input_states`. Collections with a failed element are refused by the server too.
- **Collection types:** `matchCollectionType` is the function that drag and drop uses, and direct matches come first.
- **Batch values:** one deleted dataset among several blocks the run.
- **Rerun and landing values:** `getRequestedValue` behaves like the code it replaced.
- **Security:** nothing found that looks like a vulnerability in released code.

</details>
