Run via Opus 5.5 at default effort.

# Test challenges debrief

Branch `issue_25451_runtime_output_filters`, now at `defd9516828` (was `df8c93e6472`), stacked on #25260's head `2920c747ec5`. #25260's commits are unchanged.

## What I changed

- **Rebuilt history** so `test_map_over_output_dropped_by_set_parameter` moves into the baseline commit. It passes on the base implementation, so it pins unchanged behavior: a step parameter that drops an output still means no collection and an `output_not_found` failure. To rebuild, I cherry-picked `892aee16deb` onto `2920c747ec5`, added the test, amended the commit message, then cherry-picked `e7b7444520d` (removing the second copy of the test that git's merge added), `46b3fa692dc` and `df8c93e6472`. The rebuilt tip `8005a78deef` has the same tree as `df8c93e6472` (`git diff` is empty). Old to new:
  - `892aee16deb` → `96436641b92` (Baseline tests)
  - `e7b7444520d` → `29cb8dfcdd9`
  - `46b3fa692dc` → `b4eae0be4f5`
  - `df8c93e6472` → `8005a78deef`
- **New commit `defd9516828`**, "Test the editor's form path and the step state for output filters":
  - **Refactor:** `ToolModule.output_filter_state` is now a module-level `output_filter_state(tool_inputs, state_inputs, given_at_runtime)` in `lib/galaxy/workflow/modules.py`. It only needed `self.tool.inputs`, so it can be unit tested without a module, `trans` or a step. Both call sites pass `self.tool.inputs`.
  - **New unit tests** for the step side, which no API test can tell apart with the existing test tools:
    - An unconnected dataset input with a placeholder counts as no dataset (`input is not None` gives DROP). Once given at runtime, the same filter gives RUNTIME.
    - With connections unknown (`build_module`), every dataset input is unknown.
  - **New API test** `test_build_module_offers_output_filtered_on_parameter_given_at_runtime`: `build_module` with `produce_out_1` as `ConnectedValue` or `RuntimeValue` offers `out_1`. The editor calls this on every form edit, and nothing covered it before. On the base it fails at its assertion (`['out_3'] == ['out_1', 'out_3']`).
  - **Unit test cleanup** in `test/unit/app/tools/test_output_filter_decisions.py`:
    - Dropped `test_known_values_decide`, `test_absent_dataset_is_known` and `test_filter_output_evaluates_with_known_values`. With nothing unknown, `decide_output` passes the plain state to `eval` as before, so these tested only behavior from before the branch, which the output filter API and framework tests already cover.
    - Folded the useful known-value cases into `test_known_values_are_read_alongside_unknown_ones`, which runs them with `flag` unknown, so reads go through `_PartiallyKnownValues`.
    - `_decide(*filters, unknown_inputs=...)` builds `<filter>` elements with XML escaping, replacing the `extra_filter` string splice, and the unused `state` argument is gone.
  - **API helpers:**
    - `_editor_step_output_names(workflow_id, label)` replaces three copies of the find-step-by-label-then-list-output-names code.
    - `_output_extensions` takes `step_index`, so `_assert_out_1_extensions` reuses it instead of repeating the collection fetch.

## Challenge results

**Unit tests** (`test_output_filter_decisions.py`, 32 cases after the change):
- **Kept:** the decision tests with unknown inputs. They pin a small, tricky contract: reading versus using a value, short-circuits, nested prefixed names, a conditional with an unknown selector, and `values()`/`items()`/`copy()` leaks. API tests can't reach those cases, and they use a real parsed tool rather than mocks.
- **No mocks or `SimpleNamespace` remain:** `UsesTools` parses real tool XML.

**API tests:**
- Each new or rewritten test, other than the baseline ones, fails on the base implementation at its own assertion. I checked this by reasoning, and by running the new `build_module` test and the set-parameter test against base copies of `execute.py`, `execution_helpers.py` and `modules.py`.
- The baseline `first_kept` test was reshaped in the implementation commit but asserts the same behavior. It still passes on the base, which is fine for a baseline test.

**Step-default test considered and dropped.**
- An editor test with `produce_out_1: {default: true}` passed on the base too: the editor already offered `out_1`, so it proved nothing.
- With `default: false` (a temporary probe I ran, then removed), the branch offers `out_1` and the base hides it. See the first finding below.
- The step-default rule matters for dataset inputs with a default file. The new unit test covers that through `given_at_runtime={"input"}`.

**E2E: none added.**
- The client is unchanged. The editor draws terminals straight from the `outputs` of two API payloads, the editor download style and `build_module`, and API tests now pin both.
- Drawing a step's `outputs` as terminals is existing client behavior that existing editor E2E tests already cover.
- An E2E test would add a slow, browser-dependent copy of the `build_module` assertion and catch nothing new.

## Findings for the implementer (not acted on)

1. **An unconnected parameter with a step default counts as unknown.**
   - `step_inputs_given_at_runtime` adds every input with `default_value_set`. For an unconnected parameter, though, the editor's state already holds the value: the `default: true` probe passed on the base.
   - With `default: false`, the editor offers an output that every job drops. A mapped step then builds a collection of nulls.
   - Limiting the step-default rule to dataset inputs would fix this. Connected inputs are already unknown.
   - Minor, and conservative rather than wrong.
2. **An unconnected dataset input with a `RuntimeValue` placeholder is treated as known `None` in the editor.** This is the documented intent, and the new unit test pins it. Legacy workflows that left a tool step's dataset input to be picked at run time would get the opposite answer. I didn't check whether invocation still allows that path.

## Tests run

- **Unit:** `test/unit/workflows`, `test_output_filter_decisions.py`, `test_tool_action_outputs.py` and `test_execution.py` all passed: 456 passed, 1 skipped.
- **API, on the final code:** 28 passed. That covers `test_workflows.py::TestWorkflowsApi`, `test_workflow_build_module.py` and `test_tools.py::TestToolsApi`, filtered with `-k "editor_outputs_filtered or map_over_output or delayed_map_over or build_module or output_filter"`. The probe was still in the file for that run, and removing it was the only change after.
- **API, against base copies of the implementation files:** the set-parameter test passed, and the new `build_module` test failed at its assertion.
- **Lint and types:** ruff, black and isort are clean on the changed files. mypy on `modules.py` and the unit test file reports the same error count as before the change (235, all already there, under this file set's strict settings).
- **Not run:** the full API suite, integration tests and Selenium.
