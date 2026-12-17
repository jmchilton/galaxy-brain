# Initial implementation debrief

Branch `issue_25451_runtime_output_filters` at `df8c93e6472`, stacked on #25260's head `2920c747ec5` (which includes #25201). Our commits are the four after `2920c747ec5`.

```
created .../differential-review/snapshots/20261217T171801Z-implementation-df8c93e64726.json
  implementation @ df8c93e64726 vs origin/dev (merge-base 92da2033e01f)
  first snapshot: 9 commits, 14 files, 44 hunks
```

The snapshot is against `dev`, so it includes #25260's five commits.

## What was built

- **`decide_output`** (`lib/galaxy/tools/execution_helpers.py`) evaluates an output's filters on a copy of the tool state. Reading an unknown input raises there, by prefixed name, inside conditionals, sections and repeats. It returns KEEP, DROP or RUNTIME. Reading raises, not using the value, so `flag is True` depends on `flag` the same way `flag` does. Short-circuiting on known values still drops. A conditional with an unknown selector raises on any use. `filter_output` is now `decide_output(...) is DROP` with nothing unknown.
- **Mapping** (`ExecutionTracker.plan_implicit_outputs`) skips only DROP outputs. RUNTIME outputs get a collection, and jobs that drop them fill their element with #25260's null placeholder. The unknown inputs are the mapped-over ones. For a workflow step they also include the step's unknown inputs.
- **The workflow side** (`ToolModule.output_filter_state`) names a step's unknown inputs:
  - inputs connected or with a step default (`step_inputs_given_at_runtime`);
  - parameters whose state holds a runtime placeholder.

  An unconnected dataset input is `None`. Without connections (`build_module`), every dataset input is unknown.

  Both the editor and invocation use this check. `get_all_outputs` hides only DROP outputs. `ToolModule.execute` reads the stored step state, because the invoker fills runtime values into `self.state` first.

## Decisions

- **Workflow steps count connected values as unknown** even though mapping knows them by then. This keeps the editor's offer and the step's outputs in agreement, as the issue proposes.
- **The client is unchanged.** The editor refreshes outputs only on form edits, not on canvas connections, so `build_module` counts every dataset input as unknown, not just connected ones.
- **Unmapped steps are unchanged:** the job decides, and a required consumer of a dropped output still fails with `output_not_found`. The issue accepts this.
- **Accepted trade-off with #25201:** a step connected to an output every job drops now runs on nulls. #25201's workflow tests were rewritten to pin this. `test_map_over_output_dropped_by_set_parameter` keeps a test of the `output_not_found` path, for an output dropped by a parameter set in the step.

## Tests

- New unit tests: `test/unit/app/tools/test_output_filter_decisions.py` (34). Also passing: `test/unit/workflows/`, `test_tool_action_outputs.py` and `test_execution.py` (424).
- Baseline commit `892aee16deb` pins today's behavior: the editor hides an output filtered on a connected parameter or conditional selector, and map-over results depend on list order. Every baseline test passed on unchanged code, then flipped in the change commit.
- API: all tests matching `filter|skipped|when|conditional|default|runtime` in `test_workflows.py`, `test_tools.py`, `test_tool_outputs_preview.py`, `test_tool_output_actions.py` and `test_workflow_build_module.py` pass (128). The issue's example workflow completes in both list orders.
- Not run: the full API suite, integration tests and Selenium.

## Review

[Normal review 1](subagents/normal_review_1.md). Its high finding (runtime values filled in before `execute`) was found and fixed in parallel. The leak, step-default and connection findings were fixed.

## Known gaps

- **The outputs preview can't say an output may be null.** It reports the first job's format for a RUNTIME output.
- **`_replace_data_inputs_with_job_datasets` now rarely runs.** It only serves unmapped tool-API inputs that need conversion.
- **A filter can still see the unknown value through `dict(state)`.** Copying the state that way skips the overrides that raise, and a filter can then compare the sentinel with `is`. No known filter does this.
- **`ImageMagick`-style tools create collections of empty lists** when run over lists. This is an accepted consequence in the issue.
