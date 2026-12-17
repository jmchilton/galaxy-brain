# Normal review: re-scope phase 2 (connections in the editor)

Run via Opus 5.5 at default effort, on `fea0573a390` and `45766c07092`. The reviewer ran vitest on `buildModule.test.ts` and `Index.test.ts`; all 47 tests passed.

I'll send these back to the phase 2 implementer once the phase 1 fixes commit, since both touch the same worktree:

1. **A refresh drops workflow outputs and their labels, and undo can't restore them.** Keep `workflow_outputs` for outputs a refresh hides, just as their connections are kept. Add a test that disconnects, reconnects, and checks that the label survives.
2. **Every connection change costs a full `build_module` round trip.** Add a per-step flag from the server, true when an output filter reads a dataset input, and refresh only flagged steps. Ideally the refresh also skips building `config_form`.
3. **The refresh rule is implicit.** Replace "no `inputs` and a non-empty `tool_state` keep the state" with an explicit flag, and call `check_and_update_state` on that path.
4. **A refresh in flight can write stale outputs.** After the request returns, skip the result if the step's `tool_state` or connected inputs changed meanwhile.
5. **Clear `pendingFormData` on load or reset.** The hazard predates this branch, but the fix is one line.
6. **Minor items:**
   - Watch a string key, not a new object on every recompute.
   - Test the refresh with a `tool_state` in the format the editor loads.
   - Reuse `workflow_populator.build_module` rather than a duplicate helper in the tests.

Not acted on:

- **Inserted tool steps now hide outputs whose filters test whether a dataset is present.** A newly inserted step has no connections yet, so these outputs stay hidden until the input is connected. That matches a reload. I'll mention it in the PR, not change it.
- **Edits to a tool step's `in` block don't trigger a refresh.** No editor UI edits tool-step defaults.
- **Subworkflow steps are never refreshed.** That's in scope as designed.

<details><summary>Findings</summary>

1. **Medium-high, `Index.vue:1046` and `workflowStepStore.ts:285-290`.** `updateStep` filters `workflow_outputs` down to the outputs that exist. Disconnecting `input_2` hides `out_2` and deletes its workflow-output label. Reconnecting or undoing brings `out_2` back unlabelled, because the refresh isn't an undo action. Saving then breaks parent workflows that use it as a subworkflow and reference the label.
2. **Medium, `Index.vue:1064`.** Every tool step refreshes on any change to its connected inputs, through the full `build_module`, including `config_form` / `tool.to_json`. Deleting an input step that feeds N tools sends N requests, and undo sends N more. The step shows a spinner on every connect. The `LastQueue` 1s throttle delays a form edit made right after connecting, which could make the Selenium save-after-edit tests flaky.
3. **Low-medium, `api/workflows.py` `build_module`.** The implicit rule changes behaviour for any API client that sends `tool_state` without `inputs`, and it skips `check_and_update_state`. A state missing a nested key makes `params_to_incoming` raise KeyError, so the caller gets a 500 where it used to get defaults. The editor's own callers are safe.
4. **Low, `Index.vue:1037-1046`.** If the user undoes or redoes a form edit while a refresh is in flight, the refresh then overwrites `outputs` with results computed from the old state.
5. **Low, existing problem.** `pendingFormData` survives `loadCurrent`, so a queued edit can apply to the same step id in a newly loaded workflow.

Verified working:

- Saved-format and form-format `tool_state` decode identically (`params_from_strings`), the same way saving does.
- The queue and `pendingFormData` logic is sound.
- The watcher guards for load, refactor and insert hold.
- Keeping connections to hidden outputs, shown as invalid, matches what a reload shows.

Minor:

- `toolStepConnectedInputs` returns a new object every time, so it recomputes on every step change.
- Changes to `in` don't trigger a refresh.
- On save, empty connection lists go to `step_input_defaults_changed_in_form`; `build_module` passes only non-empty ones.
- The `buildModule.test.ts` payload-shape cases are close to trivial.
- `_build_tool_module` duplicates the populator's helper.

No security issues.

</details>
