Run via claude-opus-5-6.

**Recommendation: expand by one small thing, and keep everything else.** A landing request can name a dataset as `{src, id}`, the format that the API itself uses. The run form doesn't understand it: on this branch it shows the newest dataset, and after the next history change it runs with that one. That is the swap that the branch promises to end, in a case that the issue lists ([scope 1](#1-expand-landing-requests-that-name-an-item-directly-recommended)). About 10 lines of code and 25 of tests, in a function that already does this for reruns.

Nothing else that the promise needs is missing, and no part should be taken out. The two additions of the first evaluation are in and hold up.

Evaluated at `d51d70d42ef` against `release_26.1`, by reading only. Nothing was run. A later fixup, `e05bf45f6a7`, only changes browser tests.

## Possible Decompositions

1926 added lines: about 700 are client code, 1215 tests and test helpers, 8 selectors. No option is recommended; this is for John to decide later.

| Piece | Contains | Lines added, with tests | Needs |
| --- | --- | --- | --- |
| A. Baseline | the part of `WorkflowRunChosenData.test.ts` that passes on the old code | 300 | nothing |
| B. Faster selection | `FormSelect` finds selected options through a set | 20 | nothing |
| C. Start values | `startValues.ts` for landing requests and reruns, used by both forms; scope 1 | 130 | A |
| D. Lookup | `chosenItems.ts`, `getHistoryItems`, and their tests | 340 | nothing |
| E. Data input | `FormData`, the "don't take the first option" switch of `FormSelect`, validation, messages | 220 | nothing |
| F. Workflow inputs | `WorkflowRun.vue`, `model.js`, browser tests for the run form and the landing page | 450 | A, C, D, E |
| G. Tool steps | `WorkflowRunDefaultStep.vue` with its tests | 230 | D, E |
| H. Form switch | `switchForm`, `setEnteredValues`, the `value-origin` event, `product` | 150 | C, F |
| I. Search | `historyOptions.ts`, used by both forms | 140 | D |

- **Option 1, one PR:** A to I, one commit per piece. The reviewer sees one rule in every place it applies, but it's the largest diff.
- **Option 2, two PRs by goal:** A to G, then H and I. The first is the regression of 26.1. The second is #11136 and the search, which are older. This is close to the saved [original scope](../../alts/original_scope.md).
- **Option 3, two PRs by form:** A to F and I, then G and H. Until the second lands, a tool step still can't hold an older dataset.
- **Option 4, three PRs by risk:** B and C first, small and useful alone. Then D to G and I. Then H.

D, E and F belong in one release. E alone changes nothing that users see, so it's hard to judge by itself.

## As implemented

Before a run form takes new options, it looks up the chosen items that the options lack, and keeps them. An item that can't be used blocks the run and says why. This covers both forms, tool steps, reruns, landing requests with `values`, and switching between the forms. Search offers only collections that fit.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every row of the issue, and #11136</li><li>One rule for every choice that can't be used: keep it, say why, block</li><li>Client only</li><li>Less code in both forms, as they share the loader and the start values</li></ul> | <ul><li>A landing request in the API's own format still ends in the newest dataset</li><li>Touches `FormData`, `FormSelect` and `FormDisplay`, which all tool forms use</li><li>Conflicts on the way to 26.2 and `dev`, also with two sibling branches</li></ul> |

## 1. Expand: landing requests that name an item directly (recommended)

`getRequestedValue` wraps `{src, id}` into `{values: [...]}` for reruns. Do the same for landing requests.

| Pros | Cons |
| --- | --- |
| <ul><li>Without it, the promise is broken for requests that the API accepts</li><li>The branch makes this case look fine while it's wrong, which is worse than before</li><li>The code is there and only has to be shared</li></ul> | <ul><li>Nobody has reported it</li><li>A third kind of request to test</li></ul> |

<details><summary>What happens, and exactly what to add</summary>

**Both formats are accepted.** The server checks a workflow landing request against the same model that it uses for the inputs of a run, where a dataset is `{"src": "hda", "id": "..."}`. Tool landing requests use this too. `{"values": [...]}` is the format of the form; it doesn't match the model and is stored unchecked. The tests and the browser check of this branch only use `values`.

**What the code does with `{src, id}`:**

| By reading | Shown | Submitted right away | Submitted after the history changed |
| --- | --- | --- | --- |
| `release_26.1` | the field fails with an error | the requested dataset | the requested dataset |
| This branch | the newest dataset, no message | the requested dataset | the newest dataset |

- **Before:** `FormData` reads `value.values.length` and loops over `value.values`. Both throw, so the field never submits anything, and the value from the request stays.
- **Now:** the loop became `props.value?.values ?? []`, so the field renders, with the first option. `matchedValues` still throws on mount, so nothing is submitted then. The next change of the options calls `refreshValue`, which takes the first option as the default.
- **An optional input** shows "Nothing selected", and loses the dataset at the next change.
- The lookup finds nothing to do, as `getChosenItems` passes on a value without `values`.

**To add:**

- **`startValues.ts`, `getRequestedValue`:** for a data step, wrap an item or a list of items that has an `id` and no `values`, in landing requests too. Leave `values` and data from a URL (`class: "File"`, `class: "Collection"`, `src: "url"`) as they are.
- **Tests in `WorkflowRunChosenData.test.ts`:** add `{src, id}` to the `it.each` with "opens a landing page", and one case with an older dataset and a reload. The browser test of the landing page can use this format instead of `values`.
- **Library datasets** (`src: "ldda"`): the server takes them as workflow inputs, but the lookup can't find them and would say that the item isn't in this history. That's safe, as it blocks. If it's a one-line change, treat them like a collection element that was dropped on the input, which stays usable.

</details>

## 2. Contract: back to the original scope

Take out the form switch and the search filter. **No.**

| Pros | Cons |
| --- | --- |
| <ul><li>About 290 lines less, with tests</li><li>One event less through the form components</li></ul> | <ul><li>One click would swap the choice again</li><li>The form would again offer collections that it refuses later</li><li>The reviews of both parts are done, and what they found is fixed</li></ul> |

## 3. Contract: without the faster selection in `FormSelect`

Every select in Galaxy uses this component. **No, but keep it easy to see in the history.**

| Pros | Cons |
| --- | --- |
| <ul><li>Less risk for other forms</li><li>`dev` changed the same lines</li></ul> | <ul><li>The form now keeps hundreds of chosen datasets on each reload, where the old code is too slow</li><li>Two reviews found no change in behavior</li></ul> |

## 4. The server adds the chosen items

The run form sends its values, and the server returns `pinned`, as for tool forms. **Not here.** The first evaluation's reasons still hold: the API would change in a release branch, and it needs #24219 first.

| Pros | Cons |
| --- | --- |
| <ul><li>One mechanism for all forms</li><li>The server decides what fits</li></ul> | <ul><li>An API change</li><li>Replaces a lookup that works</li></ul> |

## 5. Inputs of a case that is picked later in a tool step

The [test challenges](../../test_challenges_debrief.md) left a limit: if a conditional in a tool step is switched, the inputs of the new case get no new options. **Nothing to do.** The run form locks the conditionals and repeats of tool steps (`sustain-conditionals`, `sustain-repeats`), so a user can't get there.

| Pros | Cons |
| --- | --- |
| <ul><li>Tool steps would follow every case</li></ul> | <ul><li>No user can reach it</li><li>More code in a file that differs on `dev`</li></ul> |

## Possible follow-ups

None of these swaps a data choice, and all were so before.

- **Going back to the simple form drops edits in tool steps without a word.** It could ask first. These are parameters, not datasets: a workflow with an open dataset input in a tool step has no simple form.
- **"Simple Form" does nothing on servers with `simplified_workflow_run_ui: off`.** Hide the button there, or let it work.
- **One failed reload of the form closes it for good.** `workflowError` is never cleared, so the page says "Workflow cannot be executed" until it's opened again. Whoever clears it has to start the form on the values that it had.
- **An error message in a tool step stays** after a later reload has worked.
- **A faster filter by ID on the server** (`type_id-in`), as a small branch of its own.
- **Converted datasets in tool forms** still need an issue.

## Decided already

- The base is `release_26.1`, and only the client changes. Tool forms stay out.
- Deleted or failed items keep their name and block the run. Hidden items stay.
- An item that isn't in the history leaves the field looking empty, with a reason, and blocks the run.
- The tag of an input only narrows the list.
