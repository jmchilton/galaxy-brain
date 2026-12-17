# Normal review 1

Run via Opus 5.5 (Claude Code general-purpose subagent) at default effort, on `80305c4ec41`..`43c086bafbf`.

I acted on findings 1, 2, 5 (all three parts) and 6 in `43c086bafbf` and `df8c93e6472`:

- Parameters set at runtime are read from the decoded stored step state, since the invoker fills runtime values into `self.state` before `execute`. Found by me in parallel, with an API test (`test_map_over_output_filtered_on_runtime_parameter`).
- A conditional with an unknown selector raises on any use. Values hidden behind `values()`/`items()`/`copy()` raise too. Both have unit tests.
- Inputs with a step default count as unknown on both sides (`step_inputs_given_at_runtime`). Without connections (`build_module`), every dataset input is unknown. `from_dict` ignores empty connection entries.
- The concept is named "unknown inputs" throughout. `@skip_without_tool` moved off the helper. A connected conditional selector editor test was added, with its current-behavior version folded into the baseline commit; that rebuilt the branch history, force-pushed to the fork.

Not acted on:

- **Cleaner placement for the stored-state read (1).** Decoding `step.tool_inputs` once per `execute` is cheap next to what scheduling already does. Un-aliasing `get_runtime_state` would change state handling well beyond this branch.
- **Code that mostly stops being reached (3).** `_replace_data_inputs_with_job_datasets` still serves unmapped tool-API inputs that need conversion or come as `src: dce`, so it stays. I updated the stale comment in `test_delayed_map_over_keeps_output_filtered_on_unresolved_input_ext`. Noted for the debrief.
- **Outputs preview can't say "may be null" (4).** Out of scope; noted as a follow-up.

<details><summary>Full review</summary>

1. High: `ToolModule.get_runtime_state` aliases `self.state.inputs`. `WorkflowProgress.remaining_steps` calls `compute_runtime_state` with the step args before `execute`, filling runtime values in place, so `output_filter_state` in `execute` saw real values. The editor offered an output the mapped step dropped (`output_not_found`). Fixed in 43c086bafbf by re-decoding `step.tool_inputs`. Alternatives: compute in `inject`, or stop the aliasing.
2. Medium: `_UnknownValues` only raised on `__getitem__`/`get`; `in`, `keys()`, `values()`, `items()`, `len()`, `bool()`, iteration and `copy()` read the stale case. For example, `'b_value' in cond and cond['b_value'] == 'y'` with `cond|mode` unknown gave DROP. Sibling: `_PartiallyKnownValues.values()/items()/copy()` exposed the sentinel (`... is not None` → KEEP).
3. Medium-low: with mapped and connected inputs skipped, the DCE→HDA swap, the `UNRESOLVED_EXTENSIONS` guard and the `set_job_params` conversion are unreachable for workflows and mapped tool inputs. The delayed-map-over test now passes via RUNTIME, and its comment is stale.
4. Low-medium: `ImplicitOutputPlan` drops the decision; the preview reports the first job's format even when that element will be a null.
5. Low: (a) an unconnected data input with a step default is known `None` to both sides, but the default replaces it; (b) `build_module` data inputs are `None`, not placeholders, so connected datasets count as known `None` during live edits; (c) `from_dict` counts keys with empty connection lists.
6. Low: skip decorators on a helper; no direct test of a connected conditional selector in the editor; four names for one concept.

Sound: editor ⊆ invocation unknown sets with connections known; prefixed names match `visit_input_values` and `collection_info.collections`; `eval` reads names via `__getitem__`; delayed steps reuse their collections; the job-cache path fills missing elements via #25260 placeholders; unmapped steps unaffected.

</details>
