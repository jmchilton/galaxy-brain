Run via claude-opus-5-6.

# Thermo-nuclear review: run_form_keeps_chosen_dataset_26_1

The structure is right: one module looks up the chosen items, and the forms only pass values to it. `FormData.vue` had a simpler model, which is now in the branch. The review also found one bug, which is fixed.

Reviewed at `da3abf9d60e`. Vitest passes for `Workflow/Run`, `Form` and `Tool` (409 tests), eslint and prettier too. **Still to do:** `vue-tsc` and the browser tests, because the machine was reserved.

## Bug fixed

**Switching to the other run form could empty the requested dataset with a false message** (`29c37bac42a`). A landing request or rerun names an older dataset, the user chooses another one, the history changes, and the user opens the expanded form. That form starts on the requested dataset again, but the lookup had covered only the present choice. So the input was emptied with "isn't in this history", although the dataset was there. The lookup now covers the requested items too. The new test fails without the fix.

Two effects: the requested item stays in the list after another one is chosen, and if it isn't among the options, each reload sends one lookup for it.

## Changed

All in `49d76ce632a`.

- **One state for where the value comes from.** `awaitingSelection` and `defaultItem` excluded each other. They are now `valueOrigin`: `choice`, `default` or `lost`.
- **A choice is lost if it has no option.** All fields of a run form input have the same source, so the shown options are enough to tell. `listedOptions`, `missingItems`, the scan of `keepOptions` and the line that read `formattedOptions` for its side effect are gone. `matchedValues` is close to the released code again.
- **What was looked up replaces any other entry of the item.** This is one rule in `formattedOptions`, in place of three passes and a special case for unusable items. `pinChosenItems` takes the server's "(deleted) ..." entries out of the options, so `FormData` doesn't filter them.
- **Smaller:** the states of an item are read in one place in `chosenItems.ts`, and items named twice are looked up once.

**Visible differences**

- A hidden dataset in a tool step is listed without "(hidden)", like in a workflow input.
- A dropped item that isn't on the first page moves to the end of the list at the next reload. It leaves the list once another item is chosen and the history changes, like one found by search.

## Not changed

- **`defaultToFirstOption` in `FormSelect` stays.** Without it, `FormSelect` takes the first option as soon as a choice is lost. `release_26.2` and `dev` already have the prop with the same name, text and default, and a trial merge of that file had no conflict.
- **`missing` stays.** Only the lookup knows that a dropped item isn't in the new history; `FormData` would otherwise keep offering it.
- **The two guards against late answers stay different.** The run form accepts an answer that is newer than what it shows. With "only the latest", it might never open while jobs finish faster than it loads. A tool step has to ignore all but the latest, or it offers items of the old history.
- **The message comes from both `FormData` and `validateInputs`.** The validation reports only the first invalid input, so each input has to show its own.
- **`keepOptions` is still filled inside a computed.** That is released code, and tool forms depend on it.
- **The option shape exists three times.** As in the normal review: the other two belong to the paging code.

## For the merge to 26.2

- `FormData.vue`: `defaultOption` has to use `acceptsEmpty` in place of `props.optional`, because inputs can have a default file there.
- `run_form_repeated_datasets_26_2` passes `defaultToFirstOption` through `FormData` to `FormSelect`. Together with this branch, `defaultOption` has to check it, and `FormSelect` always gets `false`.
- A trial merge has conflicts in `FormData.vue`, `utilities.js`, `WorkflowRun.vue`, `WorkflowRunForm.vue` and `WorkflowRunDefaultStep.vue`. The old `WorkflowRunDefaultStep.test.js` was replaced by a `.ts` file there, so its new tests have to move.

<details><summary>Full review</summary>

Paths are relative to `client/src/components/`.

### 1. Structural: `FormData` keeps two states that are one (done)

`Form/Elements/FormData/FormData.vue`, `awaitingSelection` and `defaultItem`

Every place that sets one has to think about the other, and the setter resets both. The stored key of the default is compared only with the value that the default itself produced. A state with three names says the same and can't be contradictory.

### 2. Structural: three ways to answer "does this value have an option?" (done)

Same file, `selectedOptions`, `listedOptions`, `lostValues`

`selectedOptions` searches the shown options. `listedOptions` searches page and pinned options by source, then filters by missing items and offered sources. `lostValues` combines that with a scan of `keepOptions`, and reads `formattedOptions` first so that the cache is filled. All variants with a `flavor` have a single source, so the shown options contain everything that the input can offer. One finder answers all three.

`defaultOption` also checked `lostValues`. `refreshValue` handles lost values first, so the check had no effect.

### 3. Spaghetti: `formattedOptions` has three passes and a special case (done)

Same file

Pinned options with `keep`, page options, and pinned options without `keep` were added separately, with a set against duplicates and a deletion only for unusable items. The rule behind it is simple: the lookup is newer than anything else that is known about the item.

### 4. Boundary: `FormData` cleans up what the lookup already knows (done)

`Workflow/Run/chosenItems.ts`

A tool response marks unusable chosen items with `keep`. After the lookup, the same item was in `options` with one name and in `pinned` or `missing` with another, and `FormData` had to know which one counts. Now `pinChosenItems` resolves it.

### 5. Bug: requested items are looked up only as long as they are chosen (done)

`Workflow/Run/WorkflowRun.vue`, `getChosenItems`

See above. Carrying the present values over to the other form would also solve it, and would keep a choice that the user made there. But the rerun marks compare the form with the values of the model, so that is a separate change. The choice was lost on switching before this branch too.

### 6. Duplication: states and match results in `chosenItems.ts` (done)

`Object.keys(item.elements_states ?? {})` with its dataset counterpart was written twice, and so was `{ mapOverType: null }`.

### 7. `FormSelect.vue` (no change)

The lookups by identity replace two notions of "selected" with one. The prop is discussed above.

### 8. `requestState.ts`, `services.js`, `model.js`, `WorkflowRunDefaultStep.vue` (no change)

- The extraction removes a long branch from the simple form, and both forms now use it.
- `getHistoryItems` is in the right place and knows nothing about forms.
- Dropping the initial values of the server in `model.js` is the earliest place where it can be done on the client.
- `step_type: any` in `requestState.ts` is loose, but `model.js` has no types to build on.

### 9. File sizes

`FormData.vue` was already over 1000 lines. The branch adds 59 lines, fewer than before this review. Splitting it would be right, but not in a bug fix for a release. No other file comes near the limit.

</details>
