Run via Claude Opus 5.6.

# Thermo-nuclear code quality review

Reviewed `b408b549cc9` against `release_26.1`. Review only, no code was changed.

## Acted on

- **1, one model for a choice that can't be used:** done. Every such choice now keeps its value, shows its message, and blocks the run. The separate "lost" state is gone. Unlike the proposal, the field of an item from another history still looks empty, as decided for this branch. A dropped collection element is kept too.
- **2, messages that outlive their reason:** done, with a test for an undeleted dataset.
- **3, `toOption` says itself why an item can't be used:** done. Moving it to `historyOptions.ts` wasn't.
- **6, the repeated list of data step types:** done.

## Not acted on

- **4, tool steps apply only the newest answer:** an older answer lists the earlier choice as "(not in current history)", and the field would remember that entry. It only matters if the history changes faster than the server answers.
- **5 and 7, the order of page and pinned options, and the shape of the events:** both follow what was there.
- **8, a commit of its own for the faster selection:** see the baseline refactor record.
- **9, an older comment in `useFormState.ts`:** still right for the other inputs.

<details><summary>Full review</summary>

Paths are below `client/src/components/`. "Tried" means a prototype in a separate copy of the client, with Vitest. Nothing was tried in a browser.

## Verdict

Not ready as it is. The split into `chosenItems.ts`, `historyOptions.ts` and `startValues.ts` is good, and both forms now share one page loader. But an unusable choice has two separate models, and the second one is where the remaining bugs are. Merging them removes code and fixes the bugs.

I insist on 1 and 2. 3 and 4 are cheap and worth doing. The rest is optional.

## Insist

### 1. One model for a choice that can't be used, not two

A deleted or failed item keeps its value and is pinned with `unavailable`. An item that isn't in the history takes another way: it is listed in `missing`, `FormData` finds it in `lostValues`, sets its origin to `lost`, and sends `null`.

Where: `Workflow/Run/chosenItems.ts:22,45-50,76-83`, `Form/Elements/FormData/FormData.vue:79,198-203,209,234-241,303,1190-1195`, `Form/Elements/FormData/types.ts` (`ValueOrigin`), `Workflow/Run/WorkflowRunDefaultStep.vue:165`.

Why it matters, each seen with a test on this commit:

- **An optional input runs without the chosen dataset.** Choose a dataset for an optional input, switch histories, click run. The message is shown, but the workflow is invoked with `inputs: {}`. `null` is a valid value there. The same happens if a landing page names a dataset and the first lookup fails. A deleted dataset in the same input does block the run.
- **The choice can't come back.** After switching to another history and back, the input stays empty, although the dataset is there again.
- **One failed request at the start loses a requested dataset for good.** The next lookup works, but the value is already `null`. The message says that the item isn't in this history, which isn't true.
- With several datasets, one that is missing empties the whole input.
- A required input shows two messages: the one about the history, and "Please provide a value for this option."

Change:

- `pinChosenItems` pins an item that it didn't find as a placeholder: id, source, a name such as "The chosen dataset", and `unavailable: "The chosen dataset isn't in this history. Please choose another one."`. If the request failed, say that instead.
- The value stays. `validateInputs` already blocks the run for any `unavailable` item, also in optional inputs.
- Delete the `missing` prop and field, `lostValues`, the origin `lost`, and the early return in `refreshValue`. The check of `flavor` that stood for "is this a workflow run form" goes with them.
- `ValueOrigin` is then only chosen or default. `value-origin` stays, since only the input knows that it took a default. Pass the origin to `pinChosenItems`, so that a default that isn't in the history gets no placeholder and is replaced. `WorkflowRunDefaultStep` has to listen to the event for this too.
- Show the message from `FormElement`. It has the value and `pinned`, so it can call `findUnavailableItem` (`Form/utilities.js:392`), the function that also blocks the run. Then `FormData` needs no `choiceAlert`, no watcher for it and no alert on mount, and the four resets after dragging go back to `undefined` (`FormData.vue:510,1120,1124,1145,1204,1219`). Today a lasting message and the short drag messages share one slot, and every place that clears the slot has to know about it.

Tried: about 20 fewer lines outside the tests, `FormData.vue` 37 shorter. This includes finding 2, and not using `defaultToFirstOption`, which is no longer needed but can stay. All four cases above that were tested (optional input, failed first lookup for an optional input, switch and back, failed first lookup) come out right. 28 tests fail. They check the old shape: `missing`, an empty field, or the alert of `FormData`. They have to be changed. The other 398 in `Workflow/Run`, `Form` and `Tool` pass.

Watch out for:

- **The look changes.** The input shows "The chosen dataset" with the message, where it was empty. The prepared issue proposed an empty input, so this is John's decision. If it must stay empty, an optional input still has to block the run while its choice is lost.
- **Collection elements** (`dce`) aren't looked up. Without `lost`, a required input would replace one with its first option after a switch of forms. Pin a usable placeholder for them, unless `FormData` already has the element with its name. Tried: the element then also survives the switch, which it doesn't today.
- A default in a tool step after a switch of histories wasn't tried.

Merge cost: lower than now, because less of `FormData.vue` and the tool step differs. The newer releases have both files rewritten.

### 2. A message stays after its reason is gone

Where: `Form/FormDisplay.vue:205`, with `setError` in `Form/composables/useFormState.ts`.

The validation writes its message to the input. It is cleared only when a value changes. Until now that was enough, because only values could make a form invalid. Now new options can do it too. Seen with a test: delete the chosen dataset, then undelete it. "Dataset 4 has been deleted. Please choose another one." stays, and the run goes through with dataset 4.

Change: in the watcher of `validation`, clear the message of the previous result first.

```ts
(_current, previous) => {
    if (previous) {
        setError(previous[0], null);
    }
    onHighlight(validation.value, true);
    ...
```

`setError` must then take `string | null`. Tried, together with 1. Change 1 needs it, or the message about the other history stays after going back. Add the undelete case to `WorkflowRunChosenData.test.ts`.

## Worth doing

### 3. Ask once whether an item fits

Where: `Workflow/Run/chosenItems.ts:104-135,162`, `Workflow/Run/historyOptions.ts:6,36`.

`getUnusableReason` and `toOption` both call `matchInput`, and every caller needs both. `historyOptions.ts` also imports the conversion of items to options from the file about chosen items, which is the wrong way round.

Change: `toOption` also sets `unavailable`. `getUnusableReason` goes away, and the page loader becomes `items.map((item) => toOption(input, item)).filter((option) => !option.unavailable)`. Then move `DataInput`, `toOption` and its helpers to `historyOptions.ts`, and let `chosenItems.ts` import them. It keeps only the lookup and the pinning. Tried without the move: all 61 tests of the three files pass.

### 4. Two rules for late answers

Where: `Workflow/Run/WorkflowRun.vue:138-159`, `Workflow/Run/WorkflowRunDefaultStep.vue:149-159`.

The page drops an answer only if a newer one is already shown. The tool step drops every answer but the newest request's. If a history changes faster than the tool step gets its answer, the step never gets new options. Before this branch, each answer was used. By reading, not tried.

Change: use the rule of `WorkflowRun.vue` in both: drop the answer if a newer one is shown or the history is another one by now. The choice itself is safe with that, as `pinChosenItems` reads the present values. Use the same names in both files. The tool step has `optionsHistoryId` and `startedUpdates`, the page has `shownLoad` and `startedLoads`.

## Optional

5. **Two orders for the same options** (`FormData.vue:302-309,1167-1169`). `formattedOptions` lets a looked-up item replace the entry of the page. `matchedValues` takes the page first. Both filter by tag on their own. One function that returns the options of a source in one order would do for both. Also say in the comment that the server's pinned items always have `keep` and looked-up ones never do, since the `partition` depends on it.
6. **`DATA_STEP_TYPES`** (`startValues.ts:26,95`) repeats `isDataStep` from `model.js`. Use that.
7. **`update:inputValues`** (`WorkflowRun.vue:318,329`, both forms) looks like half of a two-way binding, but there is no prop `inputValues`. Call it `input-values`. `value-origin` has three payloads: an object in the form components, the bare origin from `WorkflowRunInputStep`, and two arguments from the forms. Use the object throughout.
8. **`FormSelect.vue:139-161,249-258`** is a faster lookup for every select in Galaxy, not part of this bug. It is a better version than before, and I found no change in behavior. Put it in its own commit, so it can be judged and reverted alone. `dev` has edited the same lines, so the merge will conflict there.
9. **The "Known debt" comment** (`Form/composables/useFormState.ts:225`) says that the form can't tell a default from a choice. Data inputs now can. Correct it.

## Looked at and fine

- The repeated lookup in `pinChosenItems`. Choices can change while it waits, and the alternative is to lose one.
- `defaultToFirstOption` in `FormSelect`. `dev` has the same prop with the same text.
- The counter that renders the end of the list again. The offset can't replace it, as two searches both start at 0.
- `requested_value` beside `value`. The comparison of a rerun needs the original after a switch of forms.
- `model.js` clearing the server's initial values. It is the right place, and the comment says why.
- `FormData.vue` was over 1400 lines before. The branch adds 67, and finding 1 takes back more than half.

</details>
