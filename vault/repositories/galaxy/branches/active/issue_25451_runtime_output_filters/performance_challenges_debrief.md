Run via Opus 5.5 at default effort.

# Performance challenges: issue_25451_runtime_output_filters

The branch adds no SQL: no new queries, joins, CTEs, or per-row loads. Everything it costs is
Python work per workflow step and editor requests per step. I fixed four problems in place. Two of
them were large. On tools with **no** output filters, which are most tools, the branch made every
`ToolModule.get_all_outputs` call and every tool step's `execute` walk the tool state. The editor
also sent one `build_module` refresh per filtered step after a refactor, or after copying a
workflow into another.

Measurements are from microbenchmarks in the scratchpad. They use a synthetic tool with 40 text,
10 integer, a boolean, an optional dataset, a 10-param section, a conditional and a 5x5 repeat,
plus 12 outputs. They time real `ToolModule.get_all_outputs` calls, with the module built around
a real parsed tool. I did not spin up a server against Postgres: no DB path changed.

## Acted on

Commits: `d2016b0c4d4` (server: items 1 to 3) and `1aa94614419` (editor: item 4), on top of `08cfac88dcf`. Verified with unit tests in `test/unit/workflows` and `test/unit/app/tools`, 85 targeted API tests for output filters, build_module and previews, and `Index.test.ts` (49 tests).

### 1. `get_all_outputs` walked the state for every tool, filtered or not (fixed, measured)

`get_all_outputs` ran `output_filter_state` (`make_dict_copy` plus `visit_input_values`) and
`step_parameter_defaults` (another `visit_input_values`, with a `params_to_strings`/`params_from_strings`
round trip per default) before looking at a single output. It did this even when no output has a
filter. The old `filter_output` loop cost about 2 us for such a tool. `get_all_outputs` runs per
step when the editor loads (`_workflow_to_dict_editor`), per step when saving (`get_data_outputs`
in the manager), in refactor, in tool recommendations and in `build_module`.

Fix: `ToolModule._outputs_filters_drop()` returns early when `tool_has_output_filters(tool)` is
false. It also decides every output from a single filter state (see 2).

| tool | before | after |
| --- | --- | --- |
| no output filters | 732 us per call | 8 us per call |
| 12 filtered outputs | 939 us per call | 590 us per call |

For a 300-step workflow of unfiltered tools, that is about 0.2 s of CPU taken off each editor load
and each save.

### 2. `decide_output` rebuilt the partially known state for each output (fixed, measured)

`decide_output` called `_partially_known_state(tool.inputs, ...)` on every call: about 84 us per
build for the bench tool. It also built it for outputs that have no filters. Both callers loop
over all outputs, so a tool with 12 filtered outputs built it 12 times, in the editor and again
when planning a mapped-over run.

Fix: a new `decide_outputs(tool, incoming, unknown_inputs)` builds the state once, and only when
some output has filters. `decide_output` returns KEEP straight away for an output with no filters.
`ExecutionTracker.plan_implicit_outputs` and `ToolModule` now use `decide_outputs`. This accounts
for most of the 939 to 590 us drop above.

Tests: `TestDecideOutputs` in `test/unit/app/tools/test_output_filter_decisions.py`:
- matches `decide_output` output by output;
- builds the state exactly once for 5 filtered outputs;
- builds no state for a tool without filters.

### 3. `ToolModule.execute` decoded the stored state for every tool step (fixed, measured)

Every tool step `execute` call did the following, mapped over or not and filtered or not:
- decoded `step.tool_inputs` into a second `DefaultToolState`;
- ran `output_filter_state`;
- ran `step_parameter_defaults`.

The result, `step_unknown_inputs`, is read only by `WorkflowStepExecutionTracker.unknown_inputs`
when planning a mapped-over run. That cost about 505 us per tool step per scheduling pass for the
bench tool. It is paid again whenever a delayed step is re-scheduled.

Fix: moved into `ToolModule._step_unknown_inputs()`. It is called only when `collection_info` is
set, and it returns at once for tools without output filters. It still decodes `step.tool_inputs`,
which nothing writes during invocation; `DefaultToolState.decode` builds new values with
`params_from_strings`.

### 4. Editor refresh storm after a refactor or a copy into the workflow (fixed, tested)

The refresh watcher in `Index.vue` treats a step id missing from the previous snapshot as new, and
refreshes it with one `build_module` request. Two paths added every step this way while
`loadingWorkflow` was false:
- **`onRefactor`.** `RefactorConfirmationModal` sets `loading` back to false in its `finally`,
  right after `onRefactor`'s first `await`. So `fromSimple` ran unguarded, and each tool step with
  filters was refreshed, though the server had just computed its outputs with its connections.
  This includes "upgrade all steps", which goes through refactor.
- **`copyIntoWorkflow`.** `loadingWorkflow` was reset in the same tick the action ran, before the
  watcher flushed. Every copied filtered step was refreshed, though the copy keeps the steps'
  links to each other.

Fix: `withoutOutputRefreshes(load)` keeps a counter that the watcher checks, and waits a
`nextTick` so the watcher sees the loaded steps. It does not rely on `loadingWorkflow`, which the
modal flips. The window covers only `resetStores` + `fromSimple`, and the copy action itself, not
the `getVersions` request, so a user edit made then still refreshes.

Tests in `Index.test.ts`: "doesn't refresh the steps of a refactored workflow, whose outputs the
server computed" and "doesn't refresh steps copied from another workflow, which keep their
connections". Both failed before the fix, each with a `refresh_outputs` request.

## Not acted on

- **Watcher computed cost during drags.** `refreshableStepsConnectedInputs` is recomputed on every
  step-store change, including each position update while dragging. Node benchmark: 0.25 ms for
  500 steps with half filtered, and 0.84 ms for 1000 steps all filtered, per recompute. The watcher
  body runs only when the string changes, because Vue compares primitive computed values. That fits
  a 16 ms frame and is in line with the editor's other O(steps) computeds, so I left it.
- **Duplicate selection refreshes every duplicated filtered step,** including steps whose links all
  stayed inside the selection. Redo of a copy-into also refreshes the copied steps. This is bounded
  by the selection size and limited to tools with filters. Fixing it would mean recording on each
  step the connections its outputs were computed with. Each refresh is cheap on the server
  (`from_dict`, `check_and_update_state`, `get_all_outputs`; no config form).
- **`outputs_depend_on_connections` is coarse.** It is true for any tool with a filtered output,
  including filters that read only parameters. So connection changes refresh more steps than
  needed. It is cheap to compute (`any` over outputs). A tighter rule would need a static analysis
  of the filter expressions.
- **`step_parameter_defaults` walks the whole tool** when a filtered step has any step defaults:
  about 0.36 ms for the two `visit_input_values` walks on the bench tool. It runs only for filtered
  tools now, and returns early when there are no defaults.
- **`batched_input_names`** runs once per run, not per job. It does not descend into a batch's
  `values`, so a batch of thousands of elements costs the same as a batch of one.
- **Placeholders for dropped mapped elements.** Each dropped element costs one HDA, one Dataset,
  its permissions and a file written by `set_skipped`. There is no flush in the loop: it uses
  `stage_addition`. That mechanism is mvdbeek's #25260. The branch computes the placeholder name
  once per job instead of once per placeholder, which is an improvement. But a RUNTIME output is
  now always created. So a map over thousands of elements, where most jobs drop such an output, now
  writes thousands of placeholders, where the first-job decision might have created none. That is
  the cost of a correct, consistently shaped output. It matches what when-skipped jobs already pay.
  Batching the `set_skipped` writes would be a #25260 concern.
- **`eval` compiles each filter text on every call.** This predates the branch: about 12 us per
  evaluation. Caching compiled filter code per `ToolOutput` would help tools with many filtered
  outputs, but it belongs in a separate change.
