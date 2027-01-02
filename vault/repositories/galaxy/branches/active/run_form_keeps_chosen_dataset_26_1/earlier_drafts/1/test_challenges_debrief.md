Run via claude-opus-5-6.

# Test challenges: run_form_keeps_chosen_dataset_26_1

STATUS: tests changed and green, but they found two bugs in the branch. **The first blocks: fix it before going on.**

**Since then (implementer):** both bugs are fixed. The options that match the form's values are now a plain computed list, so Vue tracks everything they read. The tool step ignores answers to an outdated request. The two tests below are added, plus one for late answers in the tool step, which fails without the guard. `test_execution_with_rules` fails only on the local server, whose tool list has no `random_lines1`. The commits are squashed, so the hashes in this file are gone.

## Bugs found

### 1. A dataset that arrives after the form was opened can't be chosen

The chosen dataset is emptied at the next reload, with "The chosen item isn't in this history or doesn't fit here", although the input offers it. This is a regression: on the old code the dataset stays.

- **Simple and expanded form, workflow input:** choose an older dataset, let the history change twice so that a new dataset arrives, choose the new one, and let the history change again.
- **Tool step:** choose a dataset and switch to another history. The input is emptied, as intended. Every dataset chosen there is emptied again right away, because the choice itself reloads the options. Seen in the browser and in Vitest.

**Cause:** `findListedOption` in `FormData.vue` is a computed that returns a function. Vue tracks only what the computed reads itself, not what the returned function reads later. So it is never computed again, and the finders in `findersBySrc` keep the options they were built from.

**Checked:** reading `props.options`, `props.pinned` and `props.tag` in the computed, before it returns the function, makes the test below and the tool step scenario pass, and no other test in the two files for `FormData` and the run forms fails. This was done in a copy; the branch is unchanged.

This test passes on the old code, so it belongs in the baseline commit. It isn't committed, because it fails on the branch in both forms. It goes into the `describe.each` of `WorkflowRunChosenData.test.ts`:

```ts
it("keeps a chosen dataset that arrived after the form was opened", async () => {
    histories.add({ hid: 1 }, { hid: 2 });
    await openForm({}, { preferSimpleForm });
    await choose(1);
    await reload();
    histories.add({ hid: 3 });
    await reload();
    await choose(3);
    await reload();
    expect(shown()).toEqual(["3: item 3"]);
    expect(errors()).toEqual([]);
});
```

After the fix, also add this to the end of `test_workflow_run_tool_step_keeps_older_dataset`, before the screenshot or after it:

```python
select_field.wait_for_and_click()
self.components.workflow_run.form_element.select_option(index="input1", text="replacement").wait_for_and_click()
error.wait_for_absent()
assert selected.wait_for_text() == "1: replacement"
```

### 2. A tool step can offer a dataset of another history

After a history switch, the dropdown of the tool step can list "1: (not in current history) older dataset". A user who picks it gets the message again and an empty input.

**Cause:** the switch starts two reloads in quick succession, and both send the old choice. The first answer empties the input. The second still contains the old dataset, marked with `keep`. By then nothing is chosen, so `pinChosenItems` has nothing to report as missing, and `FormData` adds the dataset to `keepOptions` for good. Reproduced in Vitest with two requests under way; with one request it doesn't happen.

`onUpdate` in `WorkflowRunDefaultStep.vue` has no guard against answers to an outdated choice, unlike `loadRun` in `WorkflowRun.vue`.

## What changed

| Test | Change | Why |
| --- | --- | --- |
| `WorkflowRunChosenData.test.ts`, setup | Three module mocks removed; the real run button is used | `run()` clicks it and returns what was submitted, in both forms. Before, only the simple form was checked, through a fake button. |
| Same, fake server | An optional input gets no initial value; a history switch changes the current history in the store | The server and the app work like this. |
| Same, baseline | Three cases added: rerun and landing request for an input without a label | `getRequestedValue` was extracted without a test of these keys. |
| Same, rerun; older dataset off the first page | Dropped or reduced to collections | The browser tests cover datasets. |
| Same, failed, hidden, wrong format | Moved to `chosenItems.test.ts` | They test the lookup, not the form. |
| Same, choice made during a lookup | Fixed | It passed without the code it is for, because it checked before the answer arrived. |
| `chosenItems.test.ts` | New: each reason, usable items, missing items, 250 items | The lookup needs no component to be tested. The long request was untested. |
| `WorkflowRunDefaultStep.test.js` | Two tests became one, which uses the form's event and props instead of `wrapper.vm` | The reasons are tested in `chosenItems.test.ts`. |
| `FormData.test.ts`, item not in the new history | Dropped | The tool step browser test covers it with the real server. |
| `FormData.test.ts`, message after dragging | New | The message has to come back after a drag; this was untested. |
| Tool step browser test | Also switches to another history | No browser test did. It found both bugs. |
| Browser tests, setup | `workflow_run_setup_older_dataset` in `RunsWorkflows`, and `parameter_data_selected_value` in `navigation.yml` | The setup was there three times. |

## Kept on purpose

- **`mount` instead of `shallowMount`** in `WorkflowRunChosenData.test.ts`: the bug is in how the page, the form and the input pass values to each other.
- **One module mock**, for the upload tabs, which need stores of their own and don't matter here.
- **Failed lookups and late answers** stay in Vitest, because a browser test can't time them.

## Checks

- **Baseline:** all 11 baseline tests pass on the old code.
- **Old code:** the other tests in `WorkflowRunChosenData.test.ts`, the new tool step test and the new drag test fail there at their own assertions. `chosenItems.test.ts` can't run there, because the module is new.
- **Single changes:** 14 parts of the fix were switched off one at a time in a copy. 13 make a Vitest test fail, one of them only after the fix to the test above. The 14th, hiding a missing item from the options, isn't covered: see bug 2.
- **Vitest:** everything in `Workflow/Run` and `Form` passes; the type check passes.
- **Playwright:** the three browser tests pass.
- **Autosquash:** tried in a clone, without conflicts. The baseline commit then holds exactly the version that was tested on the old code.

`test_execution_with_rules` failed in the browser run before these changes: the run button didn't appear within 20 seconds. It wasn't looked into.
