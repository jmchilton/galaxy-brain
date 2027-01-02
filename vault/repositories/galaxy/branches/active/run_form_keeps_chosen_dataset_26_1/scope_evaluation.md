Run via claude-opus-5-6.

**Since then:** the bug is fixed in the branch. The proposed test failed before the fix and passes with it.

**Recommendation: keep the scope, but fix one bug inside it before shipping.** If a request names several datasets and the form opens while another history is current, the field says that they aren't in this history. When the user then goes to the right history, the form takes only the first dataset and drops the others without a message ([details](#the-bug-to-fix)). The workflow runs on one dataset instead of several. The branch already promises both parts of this: several datasets are kept, and a choice is back once its history is. So I count it as a defect of the present scope and not as an expansion. The fix is about 5 lines and one unit test. Without it the branch would be wrong to ship, as the message itself sends users down this path.

Nothing else has to be added, and nothing should be taken out. I found no other way in which a choice, or an item that the form understood from a request, is swapped without a message.

Evaluated at `29d0da07f17` against `release_26.1`, by reading only. The bug is traced in the code, not seen in a running form. The unit test below should fail first and so confirm it.

## The bug to fix

| Step | What the form does |
| --- | --- |
| A landing page asks for datasets 1 and 2 of history A, and the user is in history B | The field is empty, says "The chosen dataset isn't in this history", and the run is blocked. Right |
| The user switches to history A | The field shows dataset 1 only, without a message, and the run is allowed. **Dataset 2 is gone** |

The same happens:

- **Without any action by the user:** the first lookup fails when the form opens, and the next history change looks the items up again.
- **After a form switch:** several datasets are chosen, the user goes to another history, switches between the simple and the expanded form, and goes back.
- **With several collections.**

It doesn't happen if the several datasets were chosen in the same form, or if the form opens in the right history.

<details><summary>Cause, fix and test</summary>

- **Cause:** `FormData` always starts on the single field (`currentField = 0`). It changes to the field for several items only in `createValue`, when the items are found. With lost items, `refreshValue` submits the value as it is and never gets there. Once the items are back, `selectedOptions` cuts them to one (`options.slice(0, 1)`), because the field is still the single one. The watcher on the options then submits that one.
- **Fix:** when the input is created with several values of which some are lost, start it on the variant with `multiple: true`. Do this only at the start, in `onMounted`. Otherwise a user who picks the single field would be sent back.
- **Test in `WorkflowRunChosenData.test.ts`:** open the form in `first` with a request for two datasets of `other`, switch to `other`, and expect both to be shown and to be in the invocation. The present tests cover several datasets in the right history, and a return to the first history with one dataset per input, but not both together.

</details>

## Possible Decompositions

1978 added lines: about 710 are client code, 1260 tests and test helpers, 8 selectors. Since the second evaluation, about 50 lines were added, for landing requests in the API's format and for library datasets. The pieces are the same. No option is recommended; this is for John to decide later.

| Piece | Contains | Lines added, with tests (about) | Needs |
| --- | --- | --- | --- |
| A. Baseline | the part of `WorkflowRunChosenData.test.ts` that passes on the old code | 300 | nothing |
| B. Faster selection | `FormSelect` finds selected options through a set | 20 | nothing |
| C. Start values | `startValues.ts` for landing requests in both formats and reruns, used by both forms | 160 | A |
| D. Lookup | `chosenItems.ts`, `getHistoryItems`, and their tests | 350 | nothing |
| E. Data input | `FormData`, the "don't take the first option" switch of `FormSelect`, validation, messages; the fix above | 220 | nothing |
| F. Workflow inputs | `WorkflowRun.vue`, `model.js`, browser tests for the run form and the landing page | 450 | A, C, D, E |
| G. Tool steps | `WorkflowRunDefaultStep.vue` with its tests | 190 | D, E |
| H. Form switch | `switchForm`, `setEnteredValues`, the `value-origin` event, `product` | 150 | C, F |
| I. Search | `historyOptions.ts`, used by both forms | 140 | D |

- **Option 1, one PR:** A to I, one commit per piece. The reviewer sees one rule in every place it applies, but it's the largest diff.
- **Option 2, two PRs by goal:** A to G, then H and I. The first is the regression of 26.1. The second is #11136 and the search, which are older.
- **Option 3, two PRs by form:** A to F and I, then G and H. Until the second lands, a tool step still can't hold an older dataset.
- **Option 4, three PRs by risk:** B and C first, small and useful alone. Then D to G and I. Then H.

The branch has six commits. They separate A, B, and parts of C and I. D to H are in one commit, so options 2 to 4 need that one split. D, E and F belong in one release.

## As implemented, with the fix (recommended)

Before a run form takes new options, it looks up the chosen items that the options lack, and keeps them. An item that can't be used blocks the run and says why. This covers both forms, tool steps, reruns, landing requests in both formats, and switching between the forms. Search offers only collections that fit.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every row of the issue, and #11136</li><li>One rule for every choice that can't be used: keep it, say why, block</li><li>Client only</li><li>Both forms share the loader and the start values</li></ul> | <ul><li>Touches `FormData`, `FormSelect` and `FormDisplay`, which all tool forms use</li><li>Conflicts on the way to 26.2 and `dev`, also with two sibling branches</li></ul> |

## As implemented, without the fix

**No.** Shipping it with the bug as a known limit.

| Pros | Cons |
| --- | --- |
| <ul><li>No further round of checks</li><li>Needs several items and another history, so it's rare</li></ul> | <ul><li>A silent loss of requested data, in the branch that is meant to end this</li><li>The user follows the form's own message and gets the wrong run</li><li>The notes say that the choice is back, which isn't true here</li></ul> |

## Contract: back to the original scope

Take out the form switch and the search filter. **No.** It doesn't avoid the bug, which also comes from landing requests.

| Pros | Cons |
| --- | --- |
| <ul><li>About 290 lines less, with tests</li><li>One event less through the form components</li></ul> | <ul><li>One click would swap the choice again</li><li>The form would again offer collections that it refuses later</li><li>Both parts are reviewed</li></ul> |

## Expand: say when a request names an input that the workflow doesn't have

A landing request names inputs by label, or by number if they have no label. If the name fits no input, the form ignores it and starts on the newest dataset, without a message. **A follow-up, not this branch.** It was the same before, and here the request is wrong, or counts from 0 where the form counts from 1.

| Pros | Cons |
| --- | --- |
| <ul><li>The last silent way from a request to another dataset that I found</li></ul> | <ul><li>Needs a decision on where to show it, and on which numbers are right</li><li>Better checked on the server when the request is made</li></ul> |

## Expand: the server adds the chosen items

The run form sends its values, and the server returns `pinned`, as for tool forms. **Not here.** It changes the API in a release branch, needs #24219 first, and replaces a lookup that works.

| Pros | Cons |
| --- | --- |
| <ul><li>One mechanism for all forms</li><li>The server decides what fits</li></ul> | <ul><li>An API change</li><li>No gain for users</li></ul> |

## Possible follow-ups

None of these blocks the branch.

- **Requests that name an unknown input**, as above.
- **An untouched first option changes with the history.** This is meant to be so. But a user who opens the list and clicks the option that is already selected hasn't "chosen" it for the form, so it follows too.
- **If the lookup fails when the form opens,** the message says that the item isn't in this history. It should say that it couldn't be looked up.
- **The names of library datasets** could be fetched.
- **Going back to the simple form drops edits in tool steps without a word.** It could ask first.
- **"Simple Form" does nothing on servers that turn the simple form off.**
- **One failed reload closes the form** until the page is opened again.
- **A faster filter by ID on the server**, as a small branch of its own.
- **Converted datasets in tool forms**, and **collection elements that the server refuses as workflow inputs**, each need an issue.

## Decided already

- The base is `release_26.1`, and only the client changes. Tool forms stay out.
- Deleted or failed items keep their name and block the run. Hidden items stay.
- An item that isn't in the history leaves the field looking empty, with a reason.
- The tag of an input only narrows the list.
