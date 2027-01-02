**Recommendation: keep the scope as implemented. No second expansion, and nothing to take out.** The branch now covers the problem in the issue: the form no longer puts its first choice into several inputs, and it says why an input is empty. What the reviews still mention has other causes, or is rare and no worse than before.

Run via opus.

Head `589f02d874a`, by reading only. The [first evaluation](earlier_drafts/1/scope_evaluation.md) asked for the note and the exception for direct matches. Both are built.

**One thing should follow soon:** a chosen dataset can be replaced by the newest one while the form is open ([scope 2](#2-keep-a-chosen-dataset-that-isnt-in-the-first-50)). I found no issue or branch record for it. It needs both, also for 26.2.

## Possible Decompositions

373 added lines: 107 are code, 4 selectors, 262 tests and fixtures. The four commits are already in a good order.

| Piece | Contains | Needs |
| --- | --- | --- |
| 1. Baseline tests | `6738a45b282` | nothing |
| 2. The mark on options | `fd1b92e3e25`, `614d98d649e`: one helper for matched datasets, then `implicit_conversion` in the API | nothing |
| 3. The fix | `589f02d874a`: rule, form, note, tests | 2 |

- **One PR**, as now.
- **Two PRs:** 2, then 1 and 3. The first changes nothing that users see.
- **The note as a PR of its own**, after 3. Until it lands, inputs are empty without a reason.

## As implemented (recommended)

Required inputs that would start on the same dataset or collection stay empty, with a note. If only one of them takes it without a conversion or mapping over it, that one keeps it.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue in both run forms, for datasets and collections</li><li>The form explains itself</li><li>A new fasta file still fills the genome input</li><li>One rule in one place. It depends only on the workflow and the history</li></ul> | <ul><li>It doesn't know values from a request or the user, so a repeat is still possible in rare cases (scope 1)</li><li>One more choice if the newest dataset was right</li><li>An input that accepts any format counts as a direct match</li></ul> |

## 1. A note when two inputs hold the same dataset

However it got there: chosen by hand, from a landing request, or because the kept input starts on the dataset that the request put elsewhere. **Not here. Own issue, for `dev`.**

| Pros | Cons |
| --- | --- |
| <ul><li>The only scope that covers every way to repeat a dataset</li><li>Also helps with mistakes made by hand</li></ul> | <ul><li>A new feature, not the rest of this fix</li><li>Sometimes the same dataset is right, and then the note is noise</li><li>Two different implementations, one for each form</li></ul> |

<details><summary>What is left without it, and a smaller version</summary>

**Left over:** a landing request puts the newest fasta file in `table`, and `genome` is filled with it too. Or the request or the user puts an older dataset in one input, and another input starts on it. Both happen today as well.

**Smaller version:** in the simple form, `buildFormInputs` could leave an input empty if its first option is already in the request. That is about 10 lines, but:

- The rule would then be in two places.
- It covers only landing requests that name a dataset in the history. Values that the user picks would still be missed.
- After a conversion, the ids differ, so it would also have to compare by hid.

**The full note:** the simple form has all values in `formData`. The expanded form has one `FormDisplay` per step, and its values aren't reactive on purpose.

</details>

## 2. Keep a chosen dataset that isn't in the first 50

If the history changes, the form loads only the first 50 options again. A chosen dataset after those isn't found, and the input takes the newest one. **The most important follow-up, but a separate one.**

| Pros | Cons |
| --- | --- |
| <ul><li>Replaces the user's own choice without a word, and the input keeps its tick</li><li>Close to the changed lines in `FormData.vue`</li></ul> | <ul><li>Another cause. A workflow with one input has it too</li><li>`FormData` is shared with tool forms</li><li>Needs decisions and tests of its own, and would hold up a finished fix</li></ul> |

<details><summary>Why it can wait for its own branch, and what it has to cover</summary>

**This branch makes it better, not worse.** An input with the mark becomes empty instead of taking the newest dataset. The run is blocked, and the note asks for a choice. Inputs without the mark behave as before.

**Its own branch has to cover:**

- **A picked option:** remember it in `keepOptions`, as `FormData` does for an uploaded or dropped dataset that isn't listed.
- **A deleted dataset:** it must not stay selected.
- **Values from a landing request or a rerun:** they have only an id, so the name must come from the server.
- **A choice that gets a new id** (scope 4): the same loss, without 50 datasets.

`fetch_import_failures_26_2` also changes `FormData.vue`. `issue_24219_pin_offpage_collections_26.1` fixes a similar loss in tool forms, on the server.

</details>

## 3. The same tag filter on server and form

The server ignores case, and `gsm` also finds `gsm:v1`. `FormData` then keeps only options with exactly that tag. **Not here. A small branch of its own.**

| Pros | Cons |
| --- | --- |
| <ul><li>Few lines: since `204772bab4a` the server filters by itself, so the check in the form could go</li><li>The server's first option would always be the one that the form shows</li></ul> | <ul><li>Changes which datasets an input offers, also in tool forms</li><li>None of the 133 IWC workflows in the local copy has a tag on an input</li><li>At worst, an input is empty without need, or a repeat is missed as today</li></ul> |

## 4. A landing request that names a dataset whose conversion is offered

The request names a fasta file for a table input. The file was converted before, so the form offers only the conversion, which has another id. **Not here. Belongs with scope 2.**

| Pros | Cons |
| --- | --- |
| <ul><li>The requested dataset would be found</li></ul> | <ul><li>Rare</li><li>Now the input can stay empty. Before, it took the first option, which was right only if that was the same file</li><li>Options would need the id of the original dataset, and the form a second way to match</li></ul> |

<details><summary>Also without a landing request</summary>

The user picks the unconverted file, and another job then converts it. After the next reload, the option has the id of the conversion, and the choice is lost. This is from reading the code, not tried.

</details>

## 5. `get_initial_value` for collections

It ignores the collection type, so the API can send a collection that the input doesn't offer. **Not here. Own issue.**

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug</li></ul> | <ul><li>The run form doesn't show it, and the rule here reads the first option instead</li><li>Also decides which collection a tool runs on if a request leaves it out</li><li>Open question: may the default be a collection that is mapped over?</li></ul> |

## 6. Label, help and note for screen readers

The label of a data input points to a wrapper, not to the select. The help and the note aren't tied to the field. **Not here. One issue for all three.**

| Pros | Cons |
| --- | --- |
| <ul><li>Helps in every form with a data input</li></ul> | <ul><li>Older than this branch. The note follows the help text</li><li>New props through `FormElement`, `FormData` and `FormSelect`</li><li>Fixing only the note would help little while the label is missing</li></ul> |

## 7. Smaller: without the exception for direct matches

All repeated inputs are emptied, also if only one takes the dataset as it is.

| Pros | Cons |
| --- | --- |
| <ul><li>A simpler rule, and no new key in the API</li><li>Two read inputs with slightly different formats would both be empty</li></ul> | <ul><li>A new fasta file empties the genome input, because a table input could convert it</li><li>The result depends on what was uploaded last</li></ul> |

**No.** It would take away a default that is usually right.

## 8. Smaller: without the note

This is the [original scope](alts/original_scope.md) for the text, with the exception kept.

| Pros | Cons |
| --- | --- |
| <ul><li>About 12 lines less, and no new text</li></ul> | <ul><li>An input that used to be filled is now empty, and nothing says why. It looks like a bug</li></ul> |

**No.**

## Decided already

- Removing `enable_unique_workflow_defaults` goes to `dev` separately.
- Tool forms, and tool steps in the expanded form, stay as they are.
- The expanded form ignores rerun values: #24176, own branch.
- Accepted in the [review](subagents/rescope_review.md): a converted dataset that the user unhid, and read inputs with slightly different formats.
