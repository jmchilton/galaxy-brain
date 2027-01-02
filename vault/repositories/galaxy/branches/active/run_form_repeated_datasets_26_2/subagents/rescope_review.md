# Review after the rescope

Run via opus.

**Afterwards:** the note was reworded to "The newest dataset that fits here also fits another input. Please choose a dataset.", it uses `formDataField`, and the prepared issue was corrected (findings 1 to 3). Findings 4 and 5 are accepted.

Head `d9e8be76016`. By reading the code; no tests or servers were run.

**Verdict:** the rule and the extra key are right, and nothing blocks. Reword the note, because it can give a wrong reason. The other points are small.

## Findings

### 1. Medium: the note can give a wrong reason

`client/src/components/Form/FormElement.vue:256` (`leftEmptyText`)

"Left empty because the newest dataset that fits here also fits another input" is right when the form opens. The note only checks that the input is marked and has no value now. So it also shows after an input lost its value, and then "Left empty because" is wrong:

- **A landing request or a rerun asks for a dataset that isn't offered**, for example from another history or after the first 50. `FormData` sends `null` when it mounts (`FormData.vue`, `onMounted`), and the note appears. It doesn't say that the requested dataset is missing. On a rerun, the simple form also marks the input as different. On a landing page, the note is all there is.
- **The user's own choice is gone after a history update**, because it was deleted or is now after the first 50.
- **The user switches to "Multiple datasets"**, chooses some and removes them all.

The second half of the sentence is true in all three cases.

**Do:** drop the "left empty" claim: **"The newest dataset that fits here also fits another input, so none was chosen for you. Please choose one."**, and the same for collections. Nothing else has to change. The lost choice itself is the paging problem from the scope evaluation, which gets its own issue.

### 2. Low: the kept input can still repeat a dataset from a landing request

`lib/galaxy/managers/workflows.py:887`

The newest dataset is a fasta file, and a landing request puts it in `table`. `genome` takes it directly, so it is filled with the same file. Both are ticked and **Run** is open. Before the rescope, `genome` stayed empty. The scope evaluation accepted this as "a small loss".

A dataset that the user picks by hand can repeat the kept one too, but then both are in view.

**Do:** no code. Correct the proposal, and the PR text when it is written. The proposal still says that the other input stays empty if a landing page sets only one, and that "all of them are left empty".

### 3. Low: `leftEmptyText` checks the type again

`FormElement.vue:257`. `formDataField`, in the same file, is already `"data"`, `"data_collection"` or `null`.

**Do:** use `formDataField.value` in place of `isData` and the second check of `props.type`.

### 4. Low: two read inputs with slightly different formats

One input accepts `fastqsanger` and `fastqsanger.gz`, the other only `fastqsanger`. If the newest file is compressed, only the first takes it directly (`DynamicCompressedArchive.matches_any`), so it is filled and ticked. It may be the file for the other one. Before the rescope, both were empty.

**Do:** accept. It is the rule as decided, the form did the same before this branch, and the other input is still empty and says why.

### 5. Low: a converted dataset that the user unhid

The source and its conversion are then both visible, with the same hid. `_page_hda_matches` (`basic.py:3169`) finds the converted dataset twice for `table`: directly, and through its source. It uses whichever the database returns first, because the query sorts only by hid. So `genome` is either kept or emptied too. No input gets a wrong dataset.

**Do:** accept. It is rare, and costs one choice at most.

## Checked, no problem

**What counts as direct**

- **The conversion exists already:** the option is the converted dataset, but the match is still an `HdaImplicitMatch`, so it is marked. The API test covers it.
- **Collections with some elements that need a conversion:** one such element marks the whole collection, also if its conversion exists. A collection of datasets that were converted earlier is direct, which is right.
- **Inputs that accept any format** are direct. Next to a `table` input, a new fasta file stays in the open one. A new table empties both. This is the rule as decided.
- **A collection listed twice**, direct and mapped over: the direct entry comes first, and sorting by hid keeps that order.

**The note**

- **Empty values:** `null`, `undefined` and `{values: []}` all end as empty. `{values: []}` from a request becomes `null` when `FormData` mounts.
- **No dataset left:** the server then sends no mark, so there is no note.
- **History updates:** mark and options change together.
- **Text inputs** have the same attribute, and the note skips them. Tool forms and tool steps never have it on a data input.
- **Language:** `localize` is used. There are no translations for the new texts, so they show in English.

**Accessibility**

- The note isn't tied to the field for screen readers. Neither are the help text and the label: `FormData` has no `id` prop, so the label points to a wrapper and not to the select.
- **Recommendation:** not here. Fixing only the note would need new props through three components. It fits an issue for all three.

**The extra key**

- The client never sends it back: `createValue` keeps `id`, `src` and `map_over_type`.
- No test compares whole options. The run form and tool form responses aren't typed in the OpenAPI schema, and no Pydantic model lists these options. So the schema doesn't change.
- Clients that read the options see one more key, and only on converted ones, as with `map_over_type`.
- `DataToolParameter` also sets it on collections, which this rule never reads. Keep it, so that the key means the same everywhere.

Tests are in [test_challenges_debrief.md](../test_challenges_debrief.md).

No security concerns.
