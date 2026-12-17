# Component - Tool Output Filters and Conditional Outputs

How an output's `<filter>` decides whether an output exists, and every place that decides it. Cover: parsing (`output.filters`, XML vs YAML sources, `ToolOutputBase`, and the parsed-model `filters` field once #24476 is on the branch); `filter_output` (`tools/execution_helpers.py`: `eval` against the incoming dict, exceptions are logged and mean "keep", `True` means drop); the per-job decision (`tools/output_planning.py`, `DefaultToolAction.execute`); the map-over planning decision on example parameters (`ExecutionTracker.plan_implicit_outputs`, `precreate_output_collections`, `_replace_data_inputs_with_job_datasets`, runtime-value replacement) and the filled-in placeholders of #25260; the workflow editor decision (`ToolModule.get_all_outputs` on `self.state.inputs`, with connected values as placeholders) and how the client renders it; and the workflow scheduler side (#24155 optional inputs consuming a filtered-out output, `output_not_found` from #25201, `MapOverPlanner`). Include a table of "decision point -> inputs it sees -> what it does on a runtime value -> on error", the framework tools that exercise each (`output_filter*.xml` in `test/functional/tools`) and the API and workflow tests that pin them. Leave out collection-type derivation (see `tool_output_collection_types_and_mapped_structure`) and the job-output association tables (see `job_output_associations`).

## Why

#25451 needs one shared "keep / drop / depends on runtime" check used by mapping and the editor, and no note says where filters are evaluated, what each site sees, or that they already disagree; `Component - Collection Tool Execution Semantics` and `Component - Workflow Editor Terminals` don't mention output filters.

## Requested by

- vault/repositories/galaxy/branches/active/issue_25451_runtime_output_filters/brain_research.md: needs the filter-evaluation sites and their differing views of runtime values before unifying them.
