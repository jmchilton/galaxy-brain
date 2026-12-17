Run via Opus 5.5 at default effort.

# Thermo-nuclear code quality review

I reviewed `2920c747ec5..4827170b980`, the branch's own diff on top of #25260, against [`thermo-nuclear-code-quality-review.md`](../../../../../agents/_shared/prompts/thermo-nuclear-code-quality-review.md). I acted on five findings, in three commits on top of `4827170b980`:

- `4bc439b997f`: the editor's module builds and output refreshes move out of `Index.vue` (finding 1).
- `742fb29c02c`: the tool step keeps its connections and step defaults apart, and `outputs_depend_on_connections` becomes a module method (findings 2 and 3).
- `e935618c6d8`: `unbuilt_collection_type` moves to `output_planning`, and the mapped output format decision gets a name (findings 4 and 5).

Behaviour stays the same, with one exception: build_module and the editor's step dicts now report `outputs_depend_on_connections: false` for steps that aren't tool steps. Before, they left the key out. The client reads the key only for tool steps.

I didn't act on six findings (6 to 11). The reasons are in the list below.

## Acted on

1. **`Index.vue` gained about 110 lines of orchestration.** The pending form values, the per-step queue, the refresh, its staleness check, the suspend counter and the connections watcher were all in a component of about 1,750 lines. The composable `composables/useStepModuleBuilds.ts` now holds them. `Index.vue` makes one call to it, and is 1,740 lines, below its 1,747 on #25260. One function used to mix the form-edit path and the refresh path. `rebuildStepModule` now dispatches to `applyFormData` or `refreshOutputs`. The composable has its own `LastQueue`. Its keys are step ids, which never collided with the `"default"` key `loadCurrent` uses, so behaviour is the same.
2. **`ToolModule` kept two derived fields in step in three places.** The two fields were `inputs_given_at_runtime` and `unconnected_step_defaults`, maintained in `from_dict`, `from_workflow_step` and `apply_step_defaults`. `apply_step_defaults` read `inputs_given_at_runtime` as "the connected inputs", which is true only before it first runs: a second call would have counted defaults as connections. The output filter state was also put together twice, from different sources. `_outputs_filters_drop` used the module's fields, and `_step_unknown_inputs` used the step.
   - The module now stores the two facts it is given: `connected_input_names`, which is None when the connections aren't known, and `step_input_defaults`.
   - The new `_output_filter_state(state_inputs)` derives the rest, and both callers use it.
   - `step_inputs_given_at_runtime` is gone.
3. **`isinstance(module, ToolModule)` guarded a flag in shared code** (build_module and `_workflow_to_dict_editor`). `outputs_depend_on_connections` is now a `WorkflowModule` method that returns False, and `ToolModule` overrides it.
4. **`unbuilt_collection_type` was in the wrong layer.** It sat in `tools/actions/__init__.py` (1.5k lines), while `output_collection_type` and its fallback `unbuilt_collection_type_fallback` live in `output_planning`. That module already holds the tolerant planning code, such as `_planned_collection`. I moved it there with the same name and signature.
5. **`planned_implicit_outputs` decided the format with a four-clause condition** that included a negated nested clause. That logic is now `_implicit_output_format(plan, job_planner)`, which uses early returns and holds the docstring that explains the null-element case.

## Not acted on

6. **The unknown-value sentinels in `execution_helpers` are "magic".** These are `_UnknownValue`, `_PartiallyKnownValues` and `_UnknownValues`, which raise on dunder access and override dict methods. The alternative is static analysis of the filter text. It can't decide `flag and input1` when `flag` is False, or nested reads like `cond['sel']`, without reimplementing `eval`. The dynamic approach is the smaller correct design, it stays inside one module behind private names, and each dunder has a test.
7. **`step_unknown_inputs` is threaded through `execute` → `_execute` → `WorkflowStepExecutionTracker`.** Both children add sibling kwargs through the same three layers: `step_declared_extensions` and `asserted_outputs`. When the first child lands, one per-step planning object should replace them. On this branch alone it would be a wrapper around one field.
8. **`batched_input_names` walks the request in parallel to `meta.py`'s classifier** (`_split_meta_inputs`, `_meta_value_classifier`). Codex's #4 was a divergence between the two. The canonical fix is to have `expand_meta_parameters` and `MappingParameters` carry the matched and multiplied names. `ExpandedT` and `MappingParameters` are built on the legacy, tool request and async paths, so that change is out of scope here.
9. **build_module has a `refresh_outputs` mode** that returns a different shape. In principle a separate endpoint is cleaner. The flag was asked for in the phase 2 review, it is isolated in `_refresh_tool_step_outputs`, and changing it now would change the API again.
10. **File sizes.** Both files were over 1k before the branch: `workflow/modules.py` is about 4.15k lines (about 150 added) and `tools/execute.py` is 1.27k (about 80 added). I considered moving `output_filter_state` and `step_parameter_defaults` to `workflow/step_output_filters.py`. But `step_parameter_defaults` builds on `step_input_form_defaults` from #25260, which lives in `modules.py`, so the move would create a circular import. It is worth doing once #25260 lands, especially as the declared-ext child adds another 150 lines there.
11. **Three silent fallbacks guard a dropped output's structure.** They are in `_mapped_output_structure`, `unbuilt_collection_type` and the `known_element_identifiers` try in the action. They share one invariant: the structure may reference an absent input. But each computes something different (a tree, a type, identifiers). Two of them now sit together in `output_planning`.

## Renames, for rebasing the children

- `ToolModule.inputs_given_at_runtime` became `ToolModule.connected_input_names`.
  - It holds the connected inputs only.
  - "Given at runtime" is now derived as `connected_input_names | step_input_defaults.keys()`.
- `ToolModule.unconnected_step_defaults` became `ToolModule.step_input_defaults`.
  - It holds every kept default, connected or not.
  - `step_parameter_defaults` leaves out the connected ones.
- `step_inputs_given_at_runtime(step)` is removed.
- New: `ToolModule._output_filter_state(state_inputs)`, which returns `(state, unknown_inputs)`.
  - In `issue_25451_asserted_outputs`, `_output_filter_decisions` becomes `decide_outputs(self.tool, *self._output_filter_state(self.state.inputs))`.
  - In `issue_25451_declared_ext_filters`, the extra `output_filter_state` arguments belong inside `_output_filter_state`. The signature of `output_filter_state` is unchanged.
- `unbuilt_collection_type` moved from `galaxy.tools.actions` to `galaxy.tools.output_planning`, with the same name and signature. The asserted child's edits to `actions/__init__.py` may conflict around the removed function.
- The client functions moved from `Index.vue` to `composables/useStepModuleBuilds.ts`:
  - `onSetData` became `setFormData` in the composable; `Index.vue` keeps the name `onSetData` as an alias.
  - `pendingFormData`, `buildStepModule`, `rebuildStepModule`, `withoutOutputRefreshes` and `refreshableStepsConnectedInputs` moved as they are.
  - `buildModule.ts` is unchanged, so the asserted child's `refreshOutputsPayload` edit still applies.

## Tests

- **Unit** (`test/unit/app/tools/test_output_filter_decisions.py`, `test_tool_action_outputs.py`, `test_meta_expansion.py`, `test/unit/workflows`): 505 passed, 1 skipped.
- **API:**
  - `test_workflow_build_module.py`, `test_tool_outputs_preview.py`, and `test_workflows.py -k "build_module or preview or output_filter or filter or step_default or default_value or map_over or editor or refactor"`: 117 passed.
  - `test_tools.py -k filter`: 15 passed.
- **Vitest** (`src/components/Workflow/Editor`, `workflowStepStore.test.ts`, `ToolFormOutputs.test.ts`): 496 passed.
- **Lint:**
  - ruff, black and isort are clean on the changed Python.
  - mypy from `lib/` is clean, apart from an existing error in `managers/notification.py`.
  - eslint and prettier are clean.
  - vue-tsc is clean. It needed `NODE_OPTIONS=--max-old-space-size=6144`; the default heap runs out of memory.
