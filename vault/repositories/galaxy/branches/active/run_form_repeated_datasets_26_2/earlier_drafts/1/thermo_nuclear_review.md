# Thermo-nuclear review

Run via opus. Head `9ec2d06f3b5`. By reading the code; no tests or servers were run.

**Verdict:** keep the structure. The server is the right place for this rule, and no restructuring would make it simpler. Two small things to change: the docstrings of the helpers, and one sentence in the proposal that isn't always true.

## Findings

### 1. Do: correct what we say about landing requests

The [proposal](../../../../../issues_incubator/incubating/run_form_same_dataset_several_inputs/proposal.md) says: "If a landing page sets only one of the inputs, the other stays empty." That is true only if both inputs have the same first option. This case still repeats a dataset:

1. Input `any` accepts any format, `table` accepts tabular. The history has `1: t.tabular` and `2: reads.bam`.
2. A landing request sets `any` to 1.
3. The server compares the first options, 2 and 1. They differ, so it sets no flag.
4. `table` is filled with 1 and ticked. Both inputs now hold 1, and **Run** is open.

The same happens in an open form if the user picks 1 for `any` and the bam file arrives later (finding 1b of the [initial review](../../subagents/initial_review.md)). Before this branch it was the same, so nothing gets worse.

**Do:** say in the proposal and the PR text that the rule covers inputs with the same first option, and doesn't look at values from a request or the user. **Don't** add a check for this to one of the forms: the rule would then live in two places.

### 2. Do: rewrite the two docstrings, and rename one helper

- `_initial_data_item` presents the first option as a way around the collection bug. The main reason is simpler: the value has only `id` and `src` (`history_item_to_json`), and the comparison needs the hid. The first option has it, and it is what the form shows.
- It returns a key to compare, not an item. `_initial_item_key` says that.
- It doesn't say when there is no value.
- "At most one of them can be meant for it, as a rule" contradicts itself: "can" and "as a rule". The same dataset is sometimes right for both.

Suggested:

```python
def _initial_item_key(input_dict: dict[str, Any]) -> tuple[str, int] | None:
    """Source and hid of the history item the run form starts a data input on, if any.

    Read from the first option, which is what the form shows: a collection input's ``value`` can be
    of a type the input doesn't offer. Compared by hid because a dataset and its implicit
    conversions have different ids but the same hid.
    """
    if not input_dict["value"]:
        return None  # optional, or nothing in the history fits
```

```python
def _unset_repeated_initial_data(input_dicts: list[dict[str, Any]]) -> None:
    """Leave data inputs empty that would start on the same history item.

    It is rarely meant for more than one of them, and the form can't tell for which.
    """
```

The rest reads well: two small typed functions, one job each, and a caller that says which inputs count.

### 3. Don't: move the rule to the client

See below. It would fix the case in finding 1, but needs more rules and gives a less predictable form.

### 4. Don't: fix `get_initial_value` for collections here

It is a real bug, but not the cause of this one, and fixing it wouldn't remove any code from this branch. See below.

## Which layer?

**Parameter classes: no.** A parameter sees only itself. `other_values` holds the other parameters of the same tool, and each workflow input is its own step. #25255 could set its flag there because its rule is about one input. This rule is about all of them, and `_workflow_to_dict_run` is the first place that has them all.

**Changing the dictionaries afterwards: fine.** The comparison needs the options, and they exist only after `to_dict`. `dev` does the same for default files (`input_dict["value"] = None`).

**Client: a fair alternative, but not better.** Only the client knows what an open form, a rerun or a landing request holds. Both forms would have to be changed:

| | Simple form | Expanded form |
| --- | --- | --- |
| Values it holds | `formData`, and `requestState` at the start | `inputs`, filled by `onDefaultStepInputs`; not reactive on purpose |
| Form component | One `FormDisplay` for all inputs | One `FormDisplay` per step, in `WorkflowRunInputStep` |
| Rerun or landing values | Yes | Never passed in (#24176) |

The best version I can think of is one function, called by both forms whenever a new model arrives:

```ts
// Workflow/Run/repeatedInputs.ts
/** Steps whose first option is also the first option of another step, or held by one. */
export function stepsToLeaveEmpty(steps: RunStep[], held: Record<string, DataValue | null>): Set<string>;
```

- `WorkflowRunFormSimple` calls it in `buildFormInputs` with `requestState` and `formData`.
- `WorkflowRunForm` calls it in a watcher on `model` with `inputs`, and passes the result to each `WorkflowRunInputStep`, which uses it in `buildLocalInputs`.
- Both then clear the value and set `default_to_first_option: false`. `FormData` stays as it is on this branch. The server code goes away.

Why I wouldn't do it:

- **Held values alone aren't enough.** If the rule only asked "does another input hold this?", choosing 1 for `results` would fill `counts` with 3 on the next history update, with a tick. That is the guess by elimination the proposal rejects. So the client needs the server's comparison as well, and gains only one extra check.
- **Held values have no hid.** `createValue` keeps `id`, `src` and `map_over_type`. The client would have to find the hid in the options, which may not include the item: a rerun value, or one after the first 50.
- **The same history would give different forms.** What starts empty would depend on the order of uploads and clicks. Now it depends only on the workflow and the history.
- **The API would still send the repeated value**, and every client would have to correct it. Now value and flag agree.

The server version costs one extra choice in some open forms (finding 1a of the initial review), and misses the case in finding 1. The note from the proposal's first alternative ("another input holds the same dataset") would be a better answer to that case. It can look at the values the form holds, and also covers datasets chosen twice by hand. That is a separate feature.

## `get_initial_value` for collections

**The bug is real.** For collections it returns the first `hdca_match`, which checks states and formats only. The options also check the collection type and the column definitions (`_classify_hdca`). So a `list:paired` input can get a `list` as its value, and the API sends it.

**Why not here:**

- **The branch would still read the first option**, because it needs the hid. Only half a sentence of a docstring would go.
- **The run form isn't affected.** `FormData` drops a value that isn't offered and takes the first option.
- **It changes more than forms.** `populate_state` uses this value when a request leaves out a parameter. So it decides which collection a tool runs on, or whether the request fails.
- **It needs a decision of its own:** may the default be a collection that the tool would be mapped over? The options include those, but the value has no `map_over_type`.

**Later, on its own branch:** override `get_initial_value` in `DataCollectionToolParameter` and use `_classify_hdca`, so that value and options share one check. That would also remove the `isinstance(self, DataToolParameter)` branch from the base class. Worth an issue.

## Also checked

- **First option and value:** for datasets they always have the same hid. Both use the same query, newest first, and entries with the same hid are merged.
- **The prop goes to `FormData` and `FormSelect`.** Both are needed: each picks a first option by itself.
- **File size:** `managers/workflows.py` was already at 2,923 lines and gets 36 more. They belong next to their only caller. A new module for them would only hide them.
- **Counting after the loop** is better than inside it: the long loop stays as it was.
