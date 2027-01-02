**What was done:** findings 1 to 7 and 9 are fixed, with tests. For 2, 3 and 6, a choice that can't be used now keeps its value, so nothing has to guess whether it was lost.

Not acted on: **8**, a parameter named like a step number. That was so before this branch.

<details><summary>Full review</summary>

Run via claude-opus-5-6.

# Review: values across the form switch, and fitting options only

Reviewed commit `0e4cc830677` in the context of the branch. Paths are relative to `client/src/components/`. Findings marked **seen** were reproduced with temporary Vitest cases on the real run form, since removed. The others are traced through the code only. The 80 tests in `Workflow/Run/` pass.

**Verdict:** the plain path works: datasets, older datasets, and parameters with `false`, `0`, an empty text, a select value and a workflow parameter survive both directions (seen). The filter uses the lookup's rule, and no wrongly hidden item was found. The gaps are in what counts as "lost", in two kinds of values that don't survive, and in lists that stop loading. Findings 1 to 4 should be fixed before this is called done.

## Medium

### 1. "Unlinked" datasets become "linked" after a switch (seen)

`Form/Elements/FormData/FormData.vue:132`

- **Sequence:** choose datasets 4 and 5 in "Multiple datasets", turn the switch to **Unlinked**, go to the other form. The value changes from `product: true` to `product: false`.
- **Result:** with two such inputs, the workflow runs on matched pairs instead of all combinations, without a message.
- **Cause:** `currentLinked` always starts as `true`, and `onMounted` submits the value again with it.
- **Fix:** start it from the value: `ref(!props.value?.product)`, and add `product` to the type of the value. Add a test.

### 2. Datasets that the user removed come back after a switch (seen)

`Workflow/Run/WorkflowRun.vue:119-126`

- **Sequence:** choose datasets 4 and 5 in "Multiple datasets", remove both, go to the other form. It shows 4 and 5 again, as a valid choice.
- **Cause:** `onInputValues` takes every change of a required input from a value to nothing for a lost item. A multiple select can also be emptied by hand.
- **Fix:** see finding 3.

### 3. "Lost" is guessed from an empty value, and the guess is wrong in three more cases (seen)

`Workflow/Run/WorkflowRun.vue:119-131`

- **Untouched input, empty history:** open the form, choose nothing, switch to an empty history. The form rightly shows no message. After a form switch it says "The chosen item isn't in this history". When a dataset is then added, the input stays empty. Without the form switch, it takes the new dataset.
- **Optional input:** choose 4, switch to another history. The input is emptied with the message. After a form switch the message is gone, and the workflow can run without the item and without any hint. `requiredDataInputs` leaves optional inputs out.
- **Back to the first history:** choose 4, switch to history B and back. The form stays empty with the message. After a form switch, 4 is chosen again.
- **Fix for 2 and 3:** only `FormData` knows why it is empty (`valueOrigin`). Let it report "lost" with the change, and pass that on, instead of deriving it from `null`. `requiredDataInputs` and the `pickBy` then go away. The new form must be told "lost" directly, not by handing it the old item.

### 4. A failed lookup during the switch empties a valid choice (seen)

`Workflow/Run/WorkflowRun.vue:241-247`

- **Sequence:** choose an item that the last reload didn't offer (found by search, or dragged in), then switch forms while the contents request fails.
- **Result:** the input is empty and says that the item isn't in this history, which is false.
- **Cause:** `switchForm` ignores the result of `pinChosenItems`. `loadRun` checks it for this reason.
- **Fix:** if the lookup fails, stay in the present form and show an error.

### 5. A short page can stop the list from loading more (traced, not checked in a browser)

`Workflow/Run/historyOptions.ts:44`, `Form/Elements/FormData/FormData.vue:473`

- **Sequence:** search for a name in a collection input. The first 50 rows have one fitting list, and the wanted one is among the next 50. One option appears, with "Loading more…" below it.
- **Cause:** the observer fires only when that line comes into view. A full page used to push it out of view. With one new option it stays in view, so nothing fires. The same happens after 11 pages without a fitting item.
- **Result:** the line stays, nothing loads, and the item seems not to exist until the list is closed and opened again.
- **Fix:** collect fitting items over several requests until there are enough to fill the list. Or ask for the next page again when `optionsMeta` changes and the line is still in view. The second also covers the limit of 11.

## Low

### 6. An inner collection that was dragged in is lost (seen)

`Workflow/Run/chosenItems.ts:28` (`HISTORY_SOURCES`), `FormData.vue` (`keepOptions`)

- **Sequence:** drag an inner list of a nested collection (`src: "dce"`) into a collection input. It survives a reload, but after a form switch the input is empty and says that the item isn't in this history.
- **Cause:** only the component knows the option. The value has just its ID, and the lookup skips this source.
- **Fix:** carry the option along, e.g. as `pinned`. If that is too much, state the limit in the pull request. Before this commit, the choice was replaced, so this is still better.

### 7. Answers of an older search can overwrite the paging of a newer one (traced)

`Workflow/Run/historyOptions.ts:32-50`

- **Sequence:** search "abc", which skips many pages, then "abd", which answers at once. The old search finishes later and sets `offset` to, say, 500. The next page of "abd" starts at 550, so 500 rows are never offered.
- This race existed, but one search can now take 11 requests in a row instead of one.
- **Fix:** number the requests per input, and stop the loop and drop the answer once a newer search has started.

### 8. A workflow parameter named like a step index gets the value of that step (traced)

`Workflow/Run/WorkflowRunForm.vue:267`, `Workflow/Run/startValues.ts:57-61`

- **Sequence:** a workflow with `${1}` in a post job action. Both kinds of values share one object, so going from the expanded to the simple form puts the value of step 1 into the parameter.
- The simple form already mixes up the two, as both inputs have the same name there. Rare, so a note is enough.

### 9. Duplicated logic

- `historyOptions.ts:49` merges options by hand. `mergeDataOptions` in `FormData/types.ts` does this and is used by tool forms and tool steps.
- `setRequestedValues` repeats the condition of `getWorkflowInputs` (`startValues.ts:30` and `:37`).
- `DataInput.options_meta` repeats `OptionsMetaEntry` of `FormData.vue`. Move that type to `types.ts`.

## Tests

Worth adding, as they guide the fixes: findings 1 to 4, each as a few lines next to the present switch tests. The present ones cover one required dataset input only. An optional input, several datasets and one parameter are missing.

## Checked by reading, no problem found

- A switch during a history reload, or a reload during the lookup of a switch.
- Rerun marks after two switches. They use `requested_value`.
- Running, hidden and deferred items, nested collections that are mapped over, extension rules. Tags are filtered by the server.
- Column definitions of sample sheets aren't compared. This is known, and the same as in the lookup.
- `has_more` and `offset` after skipped pages.

</details>
