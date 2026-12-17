Run via Opus 5.5 at default effort.

# Test challenges debrief (re-hardening, after the re-scope)

Branch `issue_25451_runtime_output_filters`, from `a54ca1db46b` to `4eacc3f7071`. I added five test-only commits and didn't rewrite history. #25260's commits (at or below `2920c747ec5`) are unchanged.

This pass covers the tests added or changed since the original scope (`git diff 09ae206e15e..HEAD`). For "fails without the change", the base is the original scope's implementation at `09ae206e15e`, with the new test tools left in place. For the placeholder tests, the base is `a54ca1db46b^`. The [first pass](earlier_drafts/1/test_challenges_debrief.md) still holds for the original-scope tests, and the re-scope didn't change what they pin.

## Commits

- **`2d6c1b441d7` Write placeholder nulls to a disk object store in the placeholder tests.**
  - `test_mapped_job_fills_dropped_output_without_its_label` patched `HistoryDatasetAssociation.set_skipped` because `MockObjectStore` can't hold a file.
  - It now uses the disk store from `galaxy.objectstore.unittest_utils`, as `test_history_imp_exp.py` does, and restores `model.Dataset.object_store` afterwards.
  - The test now also checks that the placeholder is written as a skipped `null`.
  - Both placeholder tests fail on `a54ca1db46b^` with the crash they pin (`NameMapper.NotFound: cannot find 'txt'`, and the `structured_like` error).
- **`badadb8a671` Drop output filter unit tests that the step default API tests cover.**
  - Dropped from `test_output_filter_decisions.py`:
    - The top-level boolean cases of `test_step_parameter_with_step_default_takes_it`.
    - `test_step_parameter_defaults_are_the_raw_values_jobs_get`.
    - `test_numeric_text_step_default_is_read_as_jobs_get_it`.
  - The build_module and workflow API tests pin the same things end to end: `default: false` against a stored `true`, and a numeric text default of 7 in both the editor and the invocation.
  - Kept: nested names (section, conditional), a top-level select, and dataset, set-at-runtime and connected inputs that have a step default. No API test reaches these.
- **`b703db7b20b` Make step default and refresh API tests fail without the re-scope.**
  - `test_build_module_reads_parameter_step_default` passed on `09ae206e15e`. Its three boolean cases give the same answer when `in` is ignored.
    - It is replaced by `test_build_module_reads_parameter_step_default_as_jobs_get_it`, using `output_filter_on_text_value`.
    - The form value "7" with default 7 gives `is_number_7`; the base gives `is_text_7`.
    - The form value "8" with default 7 shows that a default the user changed in the form is dropped.
    - A bug that counted parameters with defaults as unknown would offer both `is_*_7` outputs, so this case also catches what the boolean cases caught.
  - `test_build_module_counts_step_default_as_given_at_runtime` is folded into `..._decides_output_filtered_on_optional_dataset_from_connections` as a case.
    - On `09ae206e15e` the connection cases already pass, because build_module already read `input_connections`.
    - The dataset step-default case is the one the re-scope changed, and the merged test fails at that case's assertion.
  - The `outputs_depend_on_connections` assertions are gathered into `test_build_module_says_whether_outputs_depend_on_connections` (cat1 and a filtered tool). In the loaded-editor refresh test, that check moved after the refresh assertions, so the test fails at a refresh assertion on the base.
  - `_refresh_outputs` now goes through `WorkflowPopulator.build_module`, so `workflows/build_module` is posted from one place. It sends `tool_id` as the editor does.
  - `test_map_over_output_kept_by_parameter_step_default` is dropped.
    - It passed on `09ae206e15e`, which already counted the parameter as unknown and created `out_1`.
    - The numeric text test covers a step default replacing the stored value: reading the stored `""` would drop `is_number_7`.
  - The three mapped-workflow tests (runtime parameter, dropped by step default, numeric text) now share `_invoke_on_list`.
  - The two `output_filter_format_source_by_element` preview tests are merged into one test over both element orders, asserting only `format`.
    - It fails on the base at the format: `txt` instead of `None`.
    - `elements_may_be_null` is covered by the other preview tests.
- **`a26b9df0802` Test workflow outputs of missing outputs in the step store and Node.**
  - **`workflowStepStore.test.ts`:**
    - Updates keep workflow outputs of outputs a step lacks, and drop only those of the outputs they remove.
    - `setStepOutputs` keeps them.
    - The `updateStep` rule was only reached indirectly through `Index.test.ts`.
    - The first test fails on the original store at its assertion. The second fails because `setStepOutputs` doesn't exist there, which can't be avoided for a new function.
  - **`Node.test.ts`:** Node renders an invalid terminal for a workflow output of an output the step lacks. The `Node.vue` change had no test. The test fails on the original `Node.vue` (1 terminal, not 2).
  - **`Index.test.ts`:**
    - The `it.each` "doesn't refresh a step ..." cases passed on the original `Index.vue`, which never refreshes.
    - They now connect the unrefreshable step beside a refreshable one and expect exactly one refresh, for the refreshable step.
    - The store's part of "keeps the workflow output of an output a refresh hides" moved to the store test.
    - All 9 tests in the block fail on the original `Index.vue` and store with `AssertionError`s.
  - **`buildModule.test.ts`:** `connectedInputsKey` is tested by its contract: the key changes when the set of connected inputs changes, and not with order, link count or emptied inputs. Before, the test asserted the exact JSON encoding.
- **`4eacc3f7071` E2E test an editor output that follows the connection its filter reads.**
  - The re-scope changed the client. The editor now adds or hides output terminals when connections change, and no browser test covered that.
  - `test_output_filtered_on_optional_input_follows_its_connection`, in `test_workflow_editor.py`:
    - loads `output_filter_with_input_optional` with `input_2` unconnected, so there is no `out_2` terminal;
    - connects `input_2`, and `out_2` appears;
    - disconnects it, and `out_2` goes away;
    - undoes the disconnection from the Changes panel, and the connection and `out_2` come back.
  - It uses existing helpers and selectors, so `navigation.yml` is unchanged.
  - On the base, `out_2` would never appear after connecting, because the original editor doesn't refresh outputs. I reasoned that through, as the process allows, and didn't run it on the base.

## Challenge results, by test

**Python unit tests**
- `test_output_filter_decisions.py`: what's left uses real parsed tool XML, with no mocks. The kept step-default cases reach `output_filter_state` and `step_parameter_defaults` in ways no API test can.
  - **Not acted on:** these tests and the remaining step-default helper tests fail on the base with `ImportError`, because `step_parameter_defaults` is new. A unit test of a new function can't do otherwise.
- `test_tool_action_outputs.py`: I kept the placeholder tests as unit tests.
  - Getting a dropped placeholder whose label or `structured_like` crashes through the API needs a selector or an optional collection that changes per job: a mapped-over parameter connection, or an empty optional workflow input.
  - That's possible, but a long way round for two lines of fix.

**API tests**
- I ran all twelve new or rewritten API tests against the original-scope implementation, and all fail.
  - Nine fail at an assertion.
  - Three fail with `KeyError` on the new field they assert, which is the behaviour under test: `test_build_module_says_whether_outputs_depend_on_connections`, `test_map_over_where_first_job_drops_output_keeps_its_declared_format` and `test_map_over_marks_only_outputs_filtered_on_mapped_inputs`.
  - **Not acted on:** I didn't switch these to `.get()`. That would only turn the `KeyError` into an assertion on the same missing field.
- `test_map_over_where_first_job_drops_output_keeps_its_declared_format` gives the same `format` on the base. Its `elements_may_be_null` half is what fails there. I kept it because it is the literal-format partner of the merged format_source test, and the two together pin `_format_follows_inputs`.

**Vitest**
- `ToolFormOutputs.test.ts`, "says when a mapped-over output may have null elements": kept. It is small, mocks through MSW, and asserts the visible text.
- `Index.test.ts`:
  - **Kept:** the race tests (a queued form edit replaced by a refresh, a stale refresh re-requested), the duplicated-selection refresh, the inserted-step case and the form-edit payload. A browser test can't hit those reliably.
  - "refreshes a tool step's outputs when a connection to it is added or removed" overlaps the new E2E test. I kept it for what the E2E test can't see: the exact refresh payload, and that the refresh isn't an undoable action.
  - It uses `mockGetModule`, as the rest of the file does. There is no MSW handler for `build_module` to switch to cheaply.

**Not acted on**
- **Two edge cases with no test:** the `unbuilt_collection_type` fallback when `output_collection_type` raises, and the `(AttributeError, KeyError)` catch around `known_element_identifiers`. The `structured_like` placeholder test reaches both, but only for an absent optional collection.
- **E2E with Selenium:** only Playwright was run. The skill's script needs zsh, which this host doesn't have. I used a bash port, which supports only the Playwright backend.

## Tests run

- **Python unit:**
  - `test/unit/app/tools/test_tool_action_outputs.py` and `test_output_filter_decisions.py`: 71 passed.
  - On `a54ca1db46b^`'s `actions/__init__.py`, the two placeholder tests fail as expected.
- **API, at the final test code:** 55 passed. That covers all of `test_workflow_build_module.py` and `test_tool_outputs_preview.py`, plus `test_workflows.py::TestWorkflowsApi` filtered with `-k "build_module or Preview or step_default or runtime_parameter or set_parameter or numeric_text or editor_outputs_filtered or map_over_output"`.
- **API, against the original-scope implementation:** I checked out the eight non-test `lib/galaxy` files at `09ae206e15e` and restored them afterwards. All 12 new or rewritten tests fail, for the reasons above.
- **Vitest:**
  - `src/components/Workflow/Editor`, `workflowStepStore.test.ts` and `ToolFormOutputs.test.ts`: 494 passed in 48 files.
  - Against the original-scope `Index.vue`, the store and `Node.vue`, the new and changed tests fail as described.
- **E2E, Playwright:** the new test passed against this worktree's own Galaxy and Vite (`1 passed`). The screenshot `workflow_editor_output_shown_by_connection` shows `out_2` after the connection. I stopped the servers afterwards.
- **Lint and types:**
  - Python: ruff, black and isort are clean on the changed files. mypy on the two changed test modules gives 94 errors, against 95 before, all from this file set's strict defaults.
  - Client: eslint and prettier are clean, apart from one `no-explicit-any` warning in `Node.test.ts` that was already there. `vue-tsc` passes, run with `NODE_OPTIONS=--max-old-space-size=8192`.
