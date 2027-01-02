Run via claude-opus-5-6.

**Recommendation: expand, modestly, by two things.** Everything that is in the branch stays.

1. **Carry the values along when the user switches between the simple and the expanded form** (#11136, [scope 1](#1-expand-keep-the-values-when-switching-forms-recommended)). About 45 lines of code and 90 of tests.
2. **Offer only collections that the input takes, also by search and scrolling** ([scope 2](#2-expand-search-offers-only-collections-that-fit-recommended)). About 30 lines of code and 40 of tests.

The branch promises that the form never swaps a choice. One click on **Expanded workflow form** still does, without a word, and two people reported wrong runs or lost time because of it. The branch already has most of what the fix needs. The second point is a contradiction that the branch makes visible: the form offers a collection, accepts it, and refuses it at the next history change.

Evaluated at `29c37bac42a` against `release_26.1`, by reading only. Nothing was run, and the estimates are guesses from the code.

## Possible Decompositions

1383 added lines: about 500 are client code, 880 tests and test helpers, 7 selectors. No option is recommended; this is for John to decide later.

| Piece | Contains | Lines added, with tests | Needs |
| --- | --- | --- | --- |
| A. Baseline | `WorkflowRunChosenData.test.ts` as it passes on the old code | 300 | nothing |
| B. Faster selection | `FormSelect` finds selected options through a set, without the new prop | 40 | nothing |
| C. Request values | `requestState.ts`, used by both forms. The expanded form starts on the values of a landing request or rerun | 110 | A |
| D. Lookup | `chosenItems.ts`, `getHistoryItems`, and their tests | 300 | nothing |
| E. Data input | `FormData` (`missing`, `unavailable`, where the value comes from), `defaultToFirstOption`, `validateInputs`, `FormElement` | 200 | nothing |
| F. Workflow inputs | `WorkflowRun.vue`, `model.js`, browser tests for the run form and landing page | 300 | A, C, D, E |
| G. Tool steps | `WorkflowRunDefaultStep.vue` with its tests | 150 | D, E |
| H. Form switch (proposed) | scope 1 | 135 | C, F |
| I. Search (proposed) | scope 2 | 70 | D |

- **Option 1, one PR:** A to I, one commit per piece. The reviewer sees one rule in every place it applies. It's the largest diff.
- **Option 2, two PRs by form:** first A to F and I, then G and H. The first fixes the cases in the issue that most users meet. Until the second lands, tool steps in the expanded form still can't hold an older dataset.
- **Option 3, three PRs by risk:**
  1. B and C: small, useful alone, easy to review.
  2. D, E, F, G and I: the fix.
  3. H: closes #11136 by itself.
- **Option 4, by layer:** D and E, then the rest. The first PR changes nothing that users see, so it's hard to judge alone.

Whatever the split, D, E and F belong together in one release. C before F is safe: an older requested dataset then behaves in the expanded form as it does in the simple form today.

## As implemented

Before a run form takes new options, it looks up chosen items that the options lack, and keeps them. Deleted or failed items keep their name and block the run. Items of another history are emptied with a reason. Both forms, tool steps, landing requests and reruns are covered.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every row of the issue</li><li>One lookup for all cases</li><li>Client only, so it suits a release branch</li><li>Reviewed, and the bugs found are fixed</li></ul> | <ul><li>Switching forms still swaps the choice</li><li>Search offers collections that the lookup then refuses</li><li>One more request per history change if a choice is off the first page</li><li>Conflicts in five files on the way to 26.2</li></ul> |

## 1. Expand: keep the values when switching forms (recommended)

Values of the workflow inputs and workflow parameters go along in both directions. This fixes #11136, open since 2021.

| Pros | Cons |
| --- | --- |
| <ul><li>The same harm as in the issue: the newest dataset takes the place of a choice, without a message</li><li>`WorkflowRun.vue` already has the values of both forms in `inputValues`, and the lookup already covers them</li><li>Also keeps typed values</li><li>Replaces today's odd result after a landing request: the expanded form goes back to the requested dataset, not to the one chosen since</li></ul> | <ul><li>The rerun marks compare the form with `input.value`, so the requested value needs a place of its own</li><li>Some overlap with `issue_24176_rerun_full_form_prefill` on `dev`</li><li>An untouched first option counts as a choice after the switch</li></ul> |

<details><summary>Exactly what to add</summary>

- **`WorkflowRun.vue`:** one function for both directions (`showAdvanced`, `showSimple`). It runs `pinChosenItems` on the present model, writes `inputValues` to `input.value`, and then changes the form. Without the lookup, an item that was found by search since the last reload would count as lost.
- **`requestState.ts`:** keep the requested value next to the start value, e.g. as `requestedValue`. `stepsNotMatchingRequest` in the simple form compares with that one. A changed rerun then stays marked after going to the expanded form and back.
- **Lost choices:** an input that was emptied because its item isn't in the history has the value `null`. The other form would take its first option, which is the swap again. It has to stay empty, with the message. A required data input without a value, although it has options, is such a case.
- **Workflow parameters:** in the simple form they are in the same values under their name. The expanded form has them in `wpData` and doesn't report them yet.
- **Stays out:** edits in tool steps, job re-use, the target history and storage settings. The simple form can't hold tool step edits.
- **Accepted:** an untouched first option that is carried over is emptied with a message if the user later switches histories. It no longer follows the new history.
- **Tests:** in `WorkflowRunChosenData.test.ts`, both directions with a dataset found by search, a typed parameter, a lost choice and the rerun mark. The present test "starts the expanded form on the requested dataset after another one was chosen in the simple form" has to expect the chosen one. One browser test, or a few lines in an existing one.
- **For `issue_24176_rerun_full_form_prefill`:** its prefill of workflow inputs is partly covered by this branch already. Its tool steps, resource parameters and job re-use aren't. Whichever lands second has to merge `withRerunValues` and `setRequestedValues`.

</details>

## 2. Expand: search offers only collections that fit (recommended)

Search and further pages list collections of any type, and collections with failed elements. The first page and the lookup refuse them. Both forms should use the rule of the lookup.

| Pros | Cons |
| --- | --- |
| <ul><li>Without it, the form accepts a choice and says later "doesn't fit this input", or runs with it if nothing changes before</li><li>The rule exists: `matchInput` and `findReason` in `chosenItems.ts`</li><li>One function can replace three copies of the option shape, which two reviews pointed out</li><li>Options from a search get the map-over type that the lookup gives them</li></ul> | <ul><li>The filter runs in the client, so a page can have few or no fitting collections</li><li>Both components look different on `dev`, so the merge needs care</li></ul> |

<details><summary>Exactly what to add</summary>

- **`chosenItems.ts`:** export one function that turns a row of the history contents into an option, or into nothing if the input doesn't take it. `_shapeContentsRow` and `shapeContentsRow` go away, and `toPinnedOption` uses it.
- **Paging:** `has_more` has to count the rows of the answer, not the ones that are left. If no row of a page fits, fetch the next one. Otherwise the list looks empty, and "load more" doesn't fire again while it stays in view.
- **Tests:** a search in both forms with a list and a pair for a list input, a list with a failed element, and a first page without any fitting row.
- **Not needed:** a filter by collection type in the API. The history contents have none, and adding one is a server change.
- **To check while building it:** whether a nested collection chosen by search is mapped over when the workflow runs before any reload. Its option has no map-over type today.

</details>

## 3. An optional input that lost its item blocks the run

Today it's emptied with a message, and the run is allowed. A deleted item in the same input blocks. **Keep as it is. John can decide otherwise.**

| Pros of blocking | Cons of blocking |
| --- | --- |
| <ul><li>No run without an item that was asked for</li><li>The same as for deleted items</li></ul> | <ul><li>Empty is a valid value here, and the message says what happened</li><li>The user would need a way to confirm "nothing", as the input is empty already</li></ul> |

An item of the wrong kind in a landing request, such as a dataset for a collection input, ends the same way. That's a mistake in the request. Keeping its name would be nicer, but the input has no way to show an item of a kind that it doesn't take.

## 4. The server adds the chosen items

The form sends its values with the run data request, and the server returns `pinned`, as for tool forms. **Not here. A possible later step on `dev`.**

| Pros | Cons |
| --- | --- |
| <ul><li>One mechanism for tool forms and run forms</li><li>No extra request</li><li>The server's own rules decide what fits</li></ul> | <ul><li>The run form is loaded with a `GET` without values, so the API changes in a release branch</li><li>Needs #24219 first, or collections are still lost</li><li>Replaces a lookup that works</li></ul> |

`FormData` only sees `pinned`, `missing` and `unavailable`. The source can change later without touching it.

## 5. A primary-key filter for `type_id-in`

The server compares a computed string, so each lookup reads the whole history. **Not here. A small branch of its own.**

| Pros | Cons |
| --- | --- |
| <ul><li>100 datasets in 7 instead of 39 ms, in a history with 100,000 (SQLite)</li><li>Also helps the data dialog</li><li>About 15 lines, in the way the `extension` filter does it</li></ul> | <ul><li>A server change that no user would notice here: one dataset takes 17 ms, next to a reload of the whole form</li><li>The plan on Postgres isn't known</li><li>Other reviewers than for a client fix</li></ul> |

## 6. Tool forms

Older collections (#24219), and choices lost because another job converted the dataset. **Not here, as decided.**

| Pros | Cons |
| --- | --- |
| <ul><li>The same promise in every form</li></ul> | <ul><li>#24219 has a finished branch, on the server</li><li>For converted datasets, the server must say which dataset an option came from</li><li>Tool forms don't use the lookup</li></ul> |

The converted case in tool forms has no issue of its own yet. It should get one.

## 7. Smaller: leave request values in the expanded form to #24176

The branch now starts the expanded form on the inputs and parameters that a landing request or rerun names. **No, keep it.**

| Pros | Cons |
| --- | --- |
| <ul><li>Less overlap with the branch for #24176</li></ul> | <ul><li>A landing request for a workflow that needs the expanded form would start on the newest dataset</li><li>That branch covers reruns only, targets `dev` and depends on another branch</li><li>Scope 1 builds on it</li></ul> |

## 8. Smaller: only workflow inputs, without tool steps

**No.**

| Pros | Cons |
| --- | --- |
| <ul><li>About 150 lines less</li></ul> | <ul><li>The worst row of the issue stays: an older dataset can't be chosen at all</li><li>The step uses the same lookup, so little is saved</li></ul> |

## Decided already

- The base is `release_26.1`.
- Deleted or failed items keep their name and block the run. Hidden items stay. Converted ones stay on the original.
- An untouched first option that is deleted or fails blocks too, as the user saw its name.
- The tag of an input narrows the list. It isn't a condition for running.
