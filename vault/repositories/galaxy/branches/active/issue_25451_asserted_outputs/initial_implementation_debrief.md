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
