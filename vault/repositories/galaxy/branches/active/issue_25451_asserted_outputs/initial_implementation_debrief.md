Run via Claude Opus 5.5 at low effort.

# Initial implementation debrief: asserted outputs (#25451 add-on B)

Branch `issue_25451_asserted_outputs`, on the parent `issue_25451_runtime_output_filters` at `df8c93e6472`. Not pushed.

| Commit | What |
|---|---|
| `17c66a880eb` | Baseline tests for the outputs of a skipped tool job (pins `DefaultToolAction` `skip=True`) |
| `97dd370df58` | Let workflow authors assert a step output is present (backend, unit and API tests) |
| `75c241e3888` | Toggle requiring a step output in the workflow editor (client, vitest) |

## What was built

- **Storage.** A new post job action, `AssertOutputPresentAction`, on the step's output (`lib/galaxy/job_execution/actions/post.py`). It is registered in `ActionBox.actions` so `get_short_str` reads "Require output 'x' to be present." It does nothing when run on a job. `ToolModule._effective_post_job_actions` leaves it out, so it is never attached to jobs or applied to mapped-over outputs. The scope (filters and `when` only) is stated in its docstring. In .ga files it round trips in `post_job_actions` with no other change.
- **gxformat2 status.** gxformat2 0.30 has no `out:` key for it. `WorkflowStepOutput` allows extra keys, but `to_native` (in `normalized/_conversion.py`, `POST_JOB_ACTIONS` and `_build_post_job_actions`) silently drops any key it doesn't know. The action does round trip through the step-level `post_job_actions:` passthrough: export folds unknown action types there (`_build_format2_step_outputs`), and import merges them back. Galaxy needs no change for that, and an API test covers it. For an `out:` shorthand such as `out: {out_1: {assert_present: true}}`, gxformat2 would need three things:
  1. A `POST_JOB_ACTIONS` entry: `"assert_present": {"action_class": "AssertOutputPresentAction", "default": False, "arguments": lambda x: {}}`.
  2. The reverse branch in `_build_format2_step_outputs`: `elif action_type == "AssertOutputPresentAction": output_dict["assert_present"] = True`.
  3. An `assert_present: bool | None` field on `WorkflowStepOutput` in the schema (salad source and generated models).

  I added no Galaxy-side shim that lifts the key before `python_to_workflow`. It would accept workflows that planemo and other gxformat2 consumers silently strip.
- **Enforcement point.**
  - `ToolModule.execute` reads the step's asserted outputs and passes `asserted_outputs` to `execute()`. From there it goes through `WorkflowStepExecutionTracker`, `Tool.handle_single_execution` and `Tool._execute` to `ToolAction.execute`. Every action signature takes it; the actions that never run in workflows accept and ignore it.
  - `OutputPlanner(asserted_outputs=...)` always includes asserted outputs and never gives them placeholders. `dropped_asserted_outputs()` names the filter that drops each one; `dropping_filter()` in `execution_helpers.py` is factored out of `decide_output`.
  - `DefaultToolAction.execute` builds the message with `missing_asserted_outputs_message(planner, skip)`. If a message results, the job is created failed (`fail_job_at_creation`) and the skip handling does not run. A job cache hit is ignored for a failing job.
  - The tracker's implicit output planning always creates the collections of asserted outputs.
- **How a failed job looks.**
  - The job gets `state=error` and `info` set to the message, for example: "The workflow step requires output 'out_txt' to be present, but filter \`input_1.ext != 'tabular'\` drops 'out_txt'." or "...but its 'when' condition skipped this job."
  - Every output, the asserted one included, is created in the `error` state with that `misc_info` and its normal datatype, not `expression.json`.
  - A mapped element gets that errored HDA instead of a skipped null. Non-asserted dropped outputs of the same job still get nulls.
  - Collections that would discover their elements are marked population-failed with the message.
  - The job is enqueued like a skipped job, and the handler ignores it because it isn't `new`.
  - Downstream jobs fail on the errored input ("input data N is in error state"). The invocation stays `scheduled` with no messages, and the step's job summary shows the error, as for a tool failure.
  - A downstream step on a failed dynamic collection fails the invocation with `collection_failed`, as any failed collection does today.
- **Model operation tools.**
  - Their outputs can share datasets with their inputs, so they can't be put in the error state safely.
  - So when `when` skips a model operation job that asserts outputs, the action raises `MessageException`. The invocation fails as `unexpected_failure` with a clear message. That is loud, not per element.
  - Their outputs have no filters, so filters never come into it.
- **Editor.**
  - `ToolModule.asserted_outputs` is set in `from_dict` and `from_workflow_step`.
  - `get_all_outputs` offers asserted outputs even when their filters decide DROP, so the connection and the toggle stay editable.
  - `get_errors` reports "Output 'out_1' is required to be present, but the tool's output filters drop it with the step's parameters." when `decide_output` is DROP. It skips the check when nothing is asserted. This shows as a step error in the editor and run form, and as "validation errors" on import or save; the workflow can still be saved.
  - `optional` is already `False` for every offered output in the base, so "not optional" holds trivially.
  - Client: FormOutput.vue has a "Require output" boolean toggle (key `pja__<output>__AssertOutputPresentAction`), handled like the Output cleanup toggle. FormTool.vue sends the step's `post_job_actions` with `build_module` and rebuilds the step when the set of required outputs changes. So the client gets the server's step error and output list right away, which is the client message.

## How it composes

- **With the base.** The base decides KEEP / DROP / RUNTIME and fills runtime drops with nulls (#25260). Assertions change only what happens to an asserted output a job drops: a failed job instead of a null. The editor-side DROP check reuses the base's `output_filter_state` and `decide_output`. RUNTIME outputs are exactly the ones worth asserting.
- **With add-on A** (deciding `ext` filters from declared upstream formats). The two are independent and complementary. A turns some RUNTIME decisions into KEEP or DROP at edit time. With A, more contradictory assertions surface as editor step errors instead of runtime failures, and fewer outputs need an assertion. The overlap is small: both touch `ToolModule.get_all_outputs` and the editor's decision. Rebasing one on the other should be mechanical. The assertion check calls `_output_filter_decisions`, so it picks up A's better decisions for free.
- **With `list<dataset?>` typing (incubator).** An asserted RUNTIME output is the one that would type back as `list<dataset>`. This branch does the runtime half only.

## Cost and complexity

- About 250 lines of library and client code, plus about 450 lines of tests.
- No schema or database change. It reuses the PJA storage, the existing error-input propagation, and the skip code path.
- The widest part is threading one keyword through seven tool action `execute` signatures, alongside `skip`. That is noisy but flat.
- Runtime cost: one extra filter evaluation per asserted output per job, and none for steps without assertions.

## Tests run

- Unit tests: `test/unit/app/tools/`, `test/unit/job_execution/`, `test/unit/workflows/`. 1721 passed, 4 skipped. The new ones:
  - `test_tool_action_outputs.py`: the baseline skip test; asserted kept / dropped / dynamic collection / skipped / an unrelated name.
  - `test_output_filter_decisions.py`: `dropping_filter`.
  - `test_action_box.py`: `asserted_outputs`, and that the action does nothing to a job.
- API tests, new, in `lib/galaxy_test/api/test_workflows.py`, all passing:
  - `test_map_over_asserted_output_filtered_for_some_elements`: element B's job errors, its element is an errored txt not a null, and the consumer's B job doesn't run OK.
  - `test_asserted_output_filtered_on_runtime_parameter`: an unmapped step with a runtime parameter.
  - `test_asserted_output_of_a_skipped_step`: `when`.
  - `test_asserted_output_round_trips`: format2 through Galaxy's own conversion and its re-import, the .ga round trip, and that `out:` keeps `hide`.
  - `test_export_editor_rejects_asserting_an_output_its_filters_drop`.
  - `test_build_module_reports_asserting_an_output_its_filters_drop`.
- API regression set: the workflow and tool API tests matching filter, conditional, when, skip, PJA, rename, hide, change_datatype, build_module, round_trip, export_editor and validated. Of 135, 134 passed. The other was the new round-trip test, which read format2 `steps` as a list; it passes on its own after the fix.
- Client:
  - vitest: `FormOutput.test.ts` (new), `FormSection.test.ts` and `FormTool.test.js` (new cases). 10 passed.
  - eslint: only warnings in patterns the files already have.
  - prettier clean.
  - `vue-tsc --noEmit` clean; it needed `NODE_OPTIONS=--max-old-space-size=8192`.
- Lint and types:
  - ruff, black and isort clean on all changed Python files.
  - mypy on the changed files, compared with a checkout of the parent: no new errors in library code. Six strict-mode `no-untyped-def` diagnostics come from the new API test methods, which are unannotated like the 1100+ existing ones in that file. Annotating them only trades these for `untyped-decorator` errors from `skip_without_tool`.

## Out of scope

- Outputs that go missing after the job runs: discovered collections that find nothing, and `from_work_dir` files not written. This is stated in the `AssertOutputPresentAction` docstring.
- Full element-optional typing (`list<dataset?>`).
- Per-element failure for model operation steps; they fail the invocation instead.

## Open questions

- **gxformat2 key name.** `assert_present`, `required`, or something else? The shorthand needs the gxformat2 change above. Until then, the step-level `post_job_actions:` form is the only lossless one.
- **Should a DROP assertion block saving or running**, rather than being a step error the workflow can still be saved and run with? Today every job of such a step fails.
- **Rerunning a failed element job.** Rerunning a failed asserted job from the tool form is a plain tool run, so the assertion no longer applies. With the same parameters the filter drops the output again. The rerun-remap code then looks up an output the new job lacks. It is wrapped in `try/except` and logged, so the dependent jobs stay paused or failed. Should rerun keep the assertion (e.g. from `workflow_invocation_step.workflow_step`)?
- **Stale assertions.** Should `get_errors` also flag asserting an output the tool doesn't have (e.g. after a tool upgrade)? Today that assertion is silently ignored at runtime, like other stale PJAs.
- **Model operation steps.** Is failing the invocation acceptable, or should `get_errors` reject asserting their outputs on steps with `when`?

## Addressed after review

New commits on top of `75c241e3888`; history not rewritten, not pushed:

| Commit | What |
| --- | --- |
| `6356d3f548c` | Create dropped asserted outputs without building them; the rerun and enqueue fixes; the cache reset |
| `c7a73c57e8e` | Check skipped model operations before creating jobs; editor errors; runtime PJAs; dict reading |
| `7150e020b56` | Offer the toggle only on tool steps |
| `6223bf8eca6` | Type dropped asserted collections through `output_collection_type` when mapping over too |
| `d178e401a56` | Fix the model operation test's tool id; it had been skipped |

1. **(High) Dropped asserted outputs went through normal output building.**
   - `OutputPlanner.included_outputs` / `excluded_outputs` are back to plain filter behavior. A dropped asserted output is neither included nor excluded.
   - `DefaultToolAction.execute` creates each one after the normal loop, without label, `format_source`, `<actions>`, `structured_like`, `known_element_identifiers` or metadata source:
     - a dataset output becomes an errored HDA with the output's own `format` ("data" if the format follows inputs) and the default name `"<tool name> on <inputs>"`;
     - a collection output becomes an empty collection, marked failed by `fail_job_at_creation`. Its type comes from `output_collection_type`, as for other outputs, mapped or not. When that type can't be computed (e.g. `structured_like` an unset input), it falls back to the structure's type or "list". `create_collection` takes an optional `hdca_name` so the label isn't rendered.
   - Both probe tools are now unit tests in `test_tool_action_outputs.py`, as inline tool XML rather than functional test tools: `test_asserted_collection_structured_like_the_input_its_filter_checks_for` and `test_asserted_output_labelled_from_the_case_its_filter_checks_for`.
   - **Possible pre-existing issue in #25260, not changed here.** Its skipped-placeholder loop for dropped outputs of a mapped job calls `planner.name(output, data)`, which renders the output label. A label that reads a parameter of the conditional case the filter excludes would raise `NotFound` there too, without any assertion involved.
2. **(Medium) Model operation + `when` + assertion.**
   - The `MessageException` in `model_operations.py` is gone.
   - `ToolModule.execute` checks after `param_combinations` and before `completed_jobs` or any job creation. If any combination has `__when_value__ is False` and the step asserts outputs of a `DatabaseOperationTool`, it raises `FailWorkflowEvaluation` with `workflow_parameter_invalid`. Its details name the step and tool.
   - `get_errors` reports the combination. Modules get `has_when` from `step.when_expression` or the dict's `when`.
   - Test: `test_asserted_output_of_a_skipped_model_operation` uses `__FILTER_FAILED_DATASETS__`. It checks the editor error, the failed invocation message, and that the step has no jobs.
3. **(Medium) Rerun remap.**
   - `__remap_parameters` skips old outputs the new job lacks, so those dependents stay paused on the old output, cleanly. The `remapped_hdas` mapping is guarded likewise.
   - The assertion is carried into reruns: when the rerun's `rerun_remap_job_id` names a job with an `effective_workflow_invocation_step` (mapped jobs included) and no assertions were passed, `rerun_asserted_outputs` reads them from that step's PJAs. A rerun with the same dropping parameters then fails loudly.
   - Tests: `test_rerun_without_an_output_remaps_the_dependents_of_the_others`, which fails without the guard, and `test_rerun_of_a_workflow_job_keeps_the_assertions_of_its_step`.
4. **(Medium) Non-tool steps and runtime PJAs.**
   - `FormOutput.vue` shows the toggle only when `step.type === 'tool'`, with a new vitest case for a pick_value step.
   - `_effective_post_job_actions` filters `AssertOutputPresentAction` after merging runtime PJAs, so one sent through `runtime_post_job_actions` is dropped.
   - Non-tool modules' `get_errors` was not changed. Their PJAs can only come from an edited description.
5. **(Low) Enqueue.** `execute.py` builds `jobs_to_run` from the successful jobs without SKIPPED and ERROR, and uses it in both the enqueue-before-commit and the queue loops.
   - Skipped jobs flowed through `job_manager.enqueue` before. With the database queue they were ignored, since the handler selects `NEW` jobs and unassigned-job recovery queries `state == NEW`. With the in-memory queue, `__verify_in_memory_job_inputs` treats an errored job as admin-deleted.
   - Skipped jobs now get no handler assigned; nothing I found reads the handler of a skipped job.
   - Covered by the API regression set's skip and when tests, below.
6. **(Nit) Cache + LDDA.** The library-input conversion is `convert_library_inputs`. When the assertion fails and a cached job was found, `completed_job` is reset and the inputs are converted then.
7. **Minor.**
   - `AssertOutputPresentAction.asserted_outputs` reads models or dicts. `from_dict` passes the dicts.
   - `ToolModule.execute` passes `self.asserted_outputs`, its single source.
   - `get_errors` flags assertions on outputs the tool lacks. That case is added to the existing export-editor API test.
   - Removed `test_assert_output_present_does_nothing_to_a_job`. Kept `test_asserted_outputs_of_a_step`, now covering the dict form.
   - Not done: a per-step context object replacing the `asserted_outputs` keyword. It would still need threading through the same signatures alongside `skip`, which stays a separate parameter, so it didn't look cleaner.

Documented, no code:

- **Toggle race.** Two quick toggles of "Require output" each post a build_module request. Responses can arrive out of order and the older one wins. This is pre-existing in `postChanges` for any rebuild.
- **Un-asserting a DROP output** makes build_module drop that output from the step, which invalidates connections from it. That is the parent branch's DROP behavior. The assertion is what kept the output there.

Tests rerun after review:

- Unit tests (`test/unit/app/tools/`, `test/unit/workflows/`, `test/unit/job_execution/`): 1724 passed, 4 skipped, 2 xpassed.
- vitest (FormOutput, FormSection, FormTool): 11 passed.
- ruff, black, isort and prettier clean; eslint warnings only.
- mypy on the changed library files: no new errors versus `75c241e3888`.
- API regression set, the same keyword selection as before plus `rerun`, run at `c7a73c57e8e`: 139 passed, 1 skipped. The skip was the new model operation test, which first named `__FILTER_FAILED__`, a tool the test server doesn't load. With the tool id fixed, it passes.
- All `asserted`/`asserting` API tests on the final code: 6 passed before the tool id fix, then the model operation test passed alone after it.

## Rebased onto the re-scoped parent

On 2026-12-17 the branch was rebased from the parent's pre-rewrite head `df8c93e6472` onto `issue_25451_runtime_output_filters` at `a54ca1db46b`. Not pushed. The old head was `d178e401a56`.

First, on the old base, the review-fix commits were squashed into the commits they fix: the backend fixes (`6356d3f548c`, `c7a73c57e8e`, `6223bf8eca6`, `d178e401a56`) into the backend commit, and `7150e020b56` into the client commit. The tree was unchanged.

| Commit | What |
|---|---|
| `e9ed71eda27` | Baseline tests for the outputs of a skipped tool job |
| `2c1baf845c4` | Let workflow authors assert a step output is present (backend, with its review fixes) |
| `d2920ab2061` | Toggle requiring a step output in the workflow editor (client, with its review fix) |

Conflicts, all in the backend commit, and how they were resolved:

- **`tools/actions/__init__.py`**
  - B's duplicate `unbuilt_collection_type` was dropped. B now uses the parent's.
  - The dropped asserted outputs and the parent's null placeholders now share one default name, `unbuilt_name`, computed once.
  - The errored dataset variable was renamed to `failed_data`. Reusing `data` gave two new mypy `assignment` errors against later loops over `out_data`.
- **`tools/output_planning.py`**: `excluded_outputs` uses the parent's `creates()` and still leaves out asserted outputs.
- **`tools/execution_helpers.py`**: `_decide_output` reads `(filter.text or "").strip()`, as the parent does.
- **`tools/execute.py`**: implicit output planning keeps asserted outputs, as before. `elements_may_be_null` is false for an asserted output, because a job that drops it fails; its element is an error, not a null.
- **`workflow/modules.py`**
  - B's copy of the old `ToolModule.output_filter_state` method was dropped.
  - `_output_filter_decisions` now calls the parent's module-level `output_filter_state` with `step_parameter_defaults(... self.unconnected_step_defaults ...)`. So `get_all_outputs` and the `get_errors` DROP check read step defaults as known values.
- **`test_output_filter_decisions.py`**: the parent rewrote this file around an inline tool. B's `dropping_filter` test was rewritten on `self._tool(...)`.

Additions made during the rebase:

- **Refreshing keeps asserted outputs.**
  - The parent's `_refresh_tool_step_outputs` builds the module with `from_dict`, which already reads `post_job_actions` into `asserted_outputs`. So a refresh offers asserted outputs once the request carries the step's post job actions. No server change was needed.
  - `buildModule.ts` `refreshOutputsPayload` now sends `post_job_actions: step.post_job_actions ?? {}`.
  - Form edits already carry FormTool's `post_job_actions`, which `formDataPayload` passes through with the connections and `in`.
  - New API test: `test_build_module_refresh_keeps_asserted_outputs`.
  - Updated tests: `buildModule.test.ts`, and the parent's refresh payload expectation in `Index.test.ts`.
- **`outputs_depend_on_connections`** is unchanged. An asserted output can only be hidden by its filters, and any output with filters already sets the flag.

Tests at `d2920ab2061`:

- Unit tests (`test/unit/app/tools/`, `test/unit/workflows/`, `test/unit/job_execution/`): 1739 passed, 4 skipped, 2 xpassed.
- API tests:
  - `test_workflows.py -k "asserted or asserting or filter or when or default"`: 78 passed. That includes all 7 asserted tests.
  - `test_workflow_build_module.py`: 18 passed.
  - `test_tools.py -k "filter or rerun"`: 14 passed.
- vitest (FormOutput, FormSection, FormTool, Index, buildModule): 60 passed.
- prettier clean. eslint: warnings only, in patterns the files already have.
- `vue-tsc --noEmit` clean. It first needed the gitignored `packages/api-client/dist` rebuilt, because the stale build lacked the parent's `elements_may_be_null`.
- ruff, black and isort clean.
- mypy from `lib/` on the changed library files: only the existing `managers/notification.py` `render` error remains.

Still open:

- Undoing or redoing a "Require output" toggle doesn't rebuild the step, so the offered outputs and the step error can go stale until the next form edit. Form-driven rebuilds had the same gap before the rebase.
- The parent's stale-refresh check in `Index.vue` compares only `tool_state` and connections, not post job actions. A toggle during an in-flight refresh still queues its own rebuild, so this looks harmless.

### Rebased again onto the parent's baseline refactor (`cb06441fb44`)

On 2026-12-17 the branch was rebased with `git rebase --onto cb06441fb44 a54ca1db46b`, after the parent's thermo-nuclear review renames and baseline refactor. It was not pushed. New head `0c34a603d13`:

- `cbfa0269a63` Baseline tests for the outputs of a skipped tool job (still first)
- `082d3b20078` Let workflow authors assert a step output is present
- `0c34a603d13` Toggle requiring a step output in the workflow editor (applied cleanly)

How the conflicts were resolved:

- **Baseline tests (`test_tool_action_outputs.py`)**: the parent now has a `_disk_object_store()` context manager for jobs that write files when they are created. B's `_FileWritingObjectStore` and its mock patch were dropped. `_execute_writing_files` now wraps `_execute` in `_disk_object_store()`, and sits next to it in `TestToolActionOutputs`. The baseline test passes on the parent.
- **`workflow/modules.py`**
  - B's `_output_filter_decisions` is gone. `get_all_outputs` takes `self._outputs_filters_drop() - self.asserted_outputs`. `get_errors` reports `self.asserted_outputs & self._outputs_filters_drop()`. Both now go through `decide_outputs(tool, *self._output_filter_state(...))` and skip tools without filters.
  - The tool `execute` call passes the parent's `_step_unknown_inputs(...)` and B's `asserted_outputs`.
- **`tools/execution_helpers.py`**: the parent's `_decide` now wraps `_decide_and_dropping_filter(tool, output, namespace)`, which also returns the text of the filter that drops the output. `dropping_filter` calls it directly. B's `_decide_output` is gone.
- **`tools/execute.py`**: implicit output planning reads the parent's `decide_outputs`.
  - `elements_may_be_null` is still false for an asserted output.
  - `_mapped_output_structure` gets `may_be_dropped=decision is not KEEP`. Jobs can still drop an asserted output and then fail, so its structure falls back like any droppable output's. This is the same as the parent for outputs that aren't asserted.
- **`tools/actions/__init__.py`**: `unbuilt_collection_type` comes from `galaxy.tools.output_planning`. The unused `ToolOutputCollection` type import was dropped. B's other helpers stay.
- **`test_workflow_build_module.py`**: the parent's `_refresh_outputs` goes through `populators.build_module`. It now takes `**extra`, so B's test can pass `post_job_actions`.
- **`test_output_filter_decisions.py`**: B's `dropping_filter` test stays. `test_numeric_text_step_default_is_read_as_jobs_get_it` was dropped, because the parent removed it in `28b77ab77f5`.
- **Client**: `Index.test.ts` and `buildModule.ts` applied cleanly. The refresh payload test still goes through `Index`, which now calls `useStepModuleBuilds`. The stale-refresh check noted under "Still open" is now in `composables/useStepModuleBuilds.ts`, `refreshOutputs`.

Tests at `0c34a603d13`:

- Unit (`test/unit/app/tools/`, `test/unit/workflows/`, `test/unit/job_execution/`): 1752 passed, 4 skipped, 2 xpassed.
- API:
  - `test_workflows.py -k "asserted or asserting or filter or when or default"`: 77 passed, including all 7 asserted tests;
  - `test_workflow_build_module.py`: 17 passed (the parent merged two of its tests into one);
  - `test_tools.py -k "filter or rerun"`: 15 passed.
- vitest, `src/components/Workflow/Editor/` (FormOutput, FormSection, FormTool included) and `workflowStepStore.test.ts`: 483 passed.
- eslint shows only the existing warnings in `FormTool.vue`. prettier is clean. `vue-tsc --noEmit` is clean, and the api-client dist didn't need a rebuild.
- ruff, black and isort are clean. mypy from `lib/` shows only the existing `managers/notification.py` error.
