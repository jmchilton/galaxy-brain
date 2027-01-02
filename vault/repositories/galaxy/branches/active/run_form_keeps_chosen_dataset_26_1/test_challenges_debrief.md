Run via claude-opus-5-6.

# Test challenges, after the re-scope

**The challenge found one bug in `WorkflowRunDefaultStep.vue`. It is fixed, with the test below.** The guard that did nothing any more (`isOtherHistory`) is removed. Otherwise only test files changed.

The challenge of the version before is in [earlier_drafts/1](earlier_drafts/1/test_challenges_debrief.md).

## Bug: a tool step shows a TypeError after the user switches a conditional

- **Seen:** the expanded form shows "TypeError: Cannot set properties of undefined (setting 'options')" in the tool step, and the step keeps its old options.
- **When:** the user picks another case of a conditional in a tool step, and the options load again. The new case has an input that the first one didn't have. The code suggests the same for a repeat that the user adds; only the conditional was tested.
- **Cause:** `modelIndex` is built from the cases that the step was opened with. `onUpdate` looks up the inputs of the new case in it and gets `undefined`.
- **Before the branch:** the options weren't updated either, but the error only went to the console. Now the `catch` puts it in the form.

Fix in `onUpdate`, in the `visitInputs` callback:

```js
const input = this.modelIndex[name];
if (!input) {
    // The index doesn't follow the cases and repeats that the user has changed.
    return;
}
```

The test below fails on the branch and passes with the fix, tried in a copy. It is in `WorkflowRunDefaultStep.test.js` now.

```js
it("takes new options after the user has switched to another case of a conditional", async () => {
    const input = (name, id) => ({ name, type: "data", options: { hda: [{ id, src: "hda" }] } });
    const inputs = (selectedCase, id) => [
        {
            name: "mode",
            type: "conditional",
            test_param: { name: "selector", type: "select", value: selectedCase, options: [] },
            cases: ["a", "b"].map((value) => ({ value, inputs: [input(`input_${value}`, id)] })),
        },
        input("dataset", id),
    ];
    server.use(
        http.untyped.post("/api/tools/tool_id/build", () => HttpResponse.json({ inputs: inputs("b", "newer") })),
    );
    const wrapper = mountStep(inputs("a", "older"));
    const form = wrapper.findComponent(FormDisplay);
    form.vm.$emit("onChange", { "mode|selector": "b" }, true);
    await vi.waitFor(() => expect(form.props("inputs")[1]).toMatchObject(input("dataset", "newer")));
    expect(wrapper.findComponent(FormMessage).props("message")).toBeNull();
});
```

**Limit that stays:** the inputs of the newly picked case still get no new options, and a choice in them isn't looked up. So after a change of the history they can still offer a dataset of the old one. That was so before.

## Removed: a guard that did nothing visible any more

`isOtherHistory` in `loadRun` (`WorkflowRun.vue`) drops an answer for a history that the user has left. Since a lost choice now keeps its value, no test fails without the guard. The form would only show the other history for a moment. It was taken out. One difference: if the lookup fails right after such a quick switch, the form says that the choice isn't in the history until the next reload.

## Changes

| Test | Change | Why |
| --- | --- | --- |
| `WorkflowRunChosenData.test.ts` | 42 tests became 34 | See the next list. |
| Same: several inputs | New, in both forms. Replaces the test with one input | Two chosen datasets and one default go to another history, back, and there again. Each has its own message. The run stays blocked until both are chosen again. |
| Same: load and choice during a switch of the form | New | The loop in `switchForm` had no test. |
| Same: switch of the form with a dataset, a parameter and a workflow parameter | Replaces the test with one dataset | It clicks the real buttons and checks what is submitted. |
| Same: collection off the first page | Also checks an untouched default | It must not change to a newer item either. |
| Same: dropped collection | Also reloads once | The name of the element has to stay. |
| Same: choice and default after a switch of the form | One test for both, in both directions | The expanded form's report of where a value comes from was untested. |
| `WorkflowRunDefaultStep.test.js`: scrolling after a reload | New | `options_meta` had no test. |
| Same: failed lookup | New | Tool steps have their own code for it. |
| Same: older answer | The lookup is late now, not the tool request | Before, it passed without the guard after the lookup. |
| `FormData.test.ts` | Two new: an item that left the history is no longer offered; a looked-up item never becomes the default | Neither was covered. |
| `startValues.test.ts` | Dropped | The form tests cover it. It also used the origin "lost", which no longer exists, so the type check would likely have failed. |

Dropped from `WorkflowRunChosenData.test.ts`:

- **Same path as another test:** a deleted dataset of an optional input; two of the three "says again" tests; the landing page with an optional input.
- **A limit, not a rule:** the other form starts anew after all of several datasets were removed.
- **Can't fail any more:** switching to another history and right back (see the guard above).
- **Merged:** the two tests for a dataset that the input still offers, and the two for choice and default after a switch of the form.

The helpers are simpler: the fake server takes several inputs and serves a second page, `beforeNextLookupAnswer` runs once by itself, and `switchHistory` takes the history.

## Checks

- **Baseline:** the 11 baseline tests pass on `release_26.1`. Two were merged into one, so the baseline commit changes too: it has the setup and these tests.
- **New tests on the old code:** all others in the three changed files fail there, at their own assertions. `chosenItems.test.ts` and `historyOptions.test.ts` can't run there, as their modules are new.
- **Broken on purpose:** 42 parts of the code were switched off, one at a time, in a copy. 40 make a test fail. The other two are the guard above, and the first of the two checks for an outdated answer in `onUpdate`, which only saves a lookup.
- **Not run:** type check and browser tests. The browser tests were read and not changed.
