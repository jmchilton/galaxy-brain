Run via gpt-6.2-sol at high effort.

Five findings. Two are fixed, one is a decision for John, and two are left as they are. Codex's sandbox doesn't start on this host, so a first run read nothing and its empty result doesn't count. The second run, still read-only, got the diff and the surrounding files as text.

**Fixed**

- **The expanded form ignored the input named by a landing request or rerun.** True, and true before this branch: only the simple form read the request. A workflow that needs the expanded form started on the newest dataset without a word. The requested values are now set on the model when it is loaded, so both forms start on them. This covers parameters too.
- **An answer for a history the user has left could erase the choice.** True. Such answers are now ignored. The new test fails without the guard.

**For John**

- **Optional input, item of the wrong kind** (a dataset named for a collection input): the input is emptied with a message, and the run is allowed. The same goes for an item of another history. A required input blocks the run. See the open questions in the implementation debrief.

**Left**

- **A chosen dataset without the tag of the input stays usable.** The tag narrows the list; it isn't a condition for running. The form always accepted untagged datasets by drag and drop, and the server doesn't check tags of a workflow input. Dropping the choice because a tag was removed would be the swap again.
- **If the lookup fails while the form opens, the input stays empty even after the server recovers.** The user sees a message and has to choose, so no wrong data is used. During later reloads a failed lookup keeps the choice.

<details><summary>Full review</summary>

### P1 The expanded form ignores the input named by a landing or rerun

`client/src/components/Workflow/Run/WorkflowRun.vue:304` (correctness, certain)

The parent uses getRequestedValue to decide what to pin, but only WorkflowRunFormSimple applies the requested value to the input. The expanded form receives the model with a null input value, so FormData defaults to the first page option even when the requested item was successfully pinned.

**Scenario:** Open a landing for a workflow that requires the expanded form. The landing names dataset 1, which is off the first page, and dataset 60 is the first option. Dataset 1 appears in the dropdown, but the form selects dataset 60 and submits it if the user runs without editing the input.

### P1 A response for a history the user has left can erase their choice

`client/src/components/Workflow/Run/WorkflowRun.vue:145` (concurrency, certain)

The load guard compares against the last applied response. An older response can still update the form while a newer request is pending. Applying its missing items clears the value, and the newer load then reads the cleared value from inputValues.

**Scenario:** Choose a dataset in history A, switch to B, and switch back to A while B's lookup is pending. If B's lookup finishes before the new A load, the form applies B's missing result. When A finishes loading, the input stays empty even though the chosen dataset is still in A.

### P1 An item that fails the input's tag filter can still be submitted

`client/src/components/Workflow/Run/chosenItems.ts:127` (correctness, certain)

The lookup's compatibility check ignores the tag requirement. FormData already checks tags on page options through isTagAccepted(), but its new pinned path bypasses that check. The looked-up option has no unavailable message, so validation lets it through.

**Scenario:** Choose a dataset tagged reads for an input that requires that tag, then remove the tag in the history. The refreshed page excludes the dataset, but the lookup pins it as usable. The form shows no error and allows the workflow to run with it.

### P1 An incompatible source is cleared as though the item were missing

`client/src/components/Form/Elements/FormData/FormData.vue:1192` (correctness, certain)

The lookup does not use the source compatibility rules already enforced by canAcceptSrc(). Once the lookup finds the item, listedOptions discards it because its source has no valid variant. refreshValue then clears the input, losing the item's name and, for an optional input, leaving no value for validation to block.

**Scenario:** Open a landing that names a dataset from the current history for an optional collection input. The form clears the dataset and allows Run to omit the input. It should keep the dataset's name visible, explain the mismatch, and require a new choice.

### P2 A transient lookup failure permanently drops the requested item from the form

`client/src/components/Workflow/Run/chosenItems.ts:67` (correctness, certain)

A failed lookup leaves the same undefined entry as a successful lookup that found no item. On the initial load, the form applies that result and emits a cleared value. Future loads use the cleared form value instead of the request, so a later successful refresh cannot recover the original choice.

**Scenario:** Open a landing for an older dataset that is still in the current history. The first history-contents request returns HTTP 500. The form says the item is missing, and a subsequent history update after the API recovers leaves the input empty.

**Coverage:** Review was limited to the supplied text. For files supplied as diff hunks or an excerpt, only those portions were reviewed.

</details>
