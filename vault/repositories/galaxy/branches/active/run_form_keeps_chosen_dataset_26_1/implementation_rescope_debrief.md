# Re-scope: switching forms, and search

The first scope evaluation ([earlier_drafts/1/scope_evaluation.md](earlier_drafts/1/scope_evaluation.md)) recommended two small additions. Both are in the branch. The version before is [`..._alt_original_scope`](alts/original_scope.md).

## Added

1. **Switching between the simple and the expanded form keeps the values** (#11136), in both directions: datasets, collections and parameters.
   - A data input now tells the page where its value comes from: chosen, or taken by default. The other form starts in the same state, so an untouched default still follows the first option of a new history. A choice that isn't in the history goes along too, and the other form reports it again.
   - Several datasets that are set to **Unlinked** stay unlinked. This also holds for tool forms that open with such a value.
   - If the lookup in the history fails during the switch, the form stays and an error is shown.
   - The marks for changed inputs of a rerun still compare with the original run.
2. **Search and scrolling offer only collections that the input takes**, by the rule of the lookup. Both forms share one function for it (`historyOptions.ts`).
   - As a page can now have few options or none, the loader reads on until half a page fits, at most 10 pages at a time.

## Changed after the reviews

- **An item from another history keeps its value.** The field looks empty and says why, as before, but the value stays underneath. So the run is blocked for optional inputs too, until the user picks another item or "Nothing selected", and the choice is back when the user returns to its history.

## Changed from the evaluation's plan

- It proposed to guess from an empty required input that its choice was lost. The review found four cases where that guess was wrong, so the input reports it instead. That takes one more event through the form components, next to `load-more`.

## Left as it is

- Edits in tool steps, job re-use, the target history and storage settings don't go along. The simple form can't hold tool step edits.
- A collection element that was dragged into an input goes along, but the other form doesn't know its name and calls it "Collection element".
- If the user removes all of several datasets and then switches, the other form starts on its first option, as a new form does.
- A workflow parameter whose name is the number of a step shares its value with that step in the simple form. That was so before.

Review: [subagents/rescope_review.md](subagents/rescope_review.md).
