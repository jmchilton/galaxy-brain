Run via Claude Opus 5.5 at low effort.

# Initial implementation debrief: declared-ext output filters (#25451 add-on A)

Branch `issue_25451_declared_ext_filters`, on the parent `issue_25451_runtime_output_filters` at `df8c93e6472`. Commits (not pushed):

- `50b28e8407f` Baseline tests for output filters on the datatype of an upstream output
- `0dbf41feebb` Decide output filters on a connected dataset's datatype from the upstream's declared format

## What was built

A connected `data` input whose dataset datatype the workflow fixes is no longer fully unknown to output filters. Its `ext` (and `extension`) are known. Any other read still makes the filter RUNTIME.

- `fixed_output_format(output)` (`lib/galaxy/tools/execution_helpers.py`) returns the format every dataset of a tool output is created with, or None. It returns None for:
  - a non-`ToolOutput` output (collections, expression outputs);
  - `format_source`, any `change_format`, or a format `<action>` (searched through action conditionals);
  - `<discover_datasets assign_primary_output="true">`;
  - formats `input`, `data`, `auto` and `_sniff_`. `data`/`auto` are the formats a job can still set when it finishes.

  The legacy default collector on every `<data>` doesn't count.
- `step_input_declared_formats(trans, step)` (`lib/galaxy/workflow/modules.py`) maps each connected input to its upstream's fixed format. It applies only when the input:
  - has exactly one connection and no step default;
  - comes from a tool step with no `when`;
  - comes from an output with no ChangeDatatypeAction on that step and no `<filter>`, so the output is never null.

  It finds the upstream tool from the injected `step.module` during invocation. Otherwise it builds a view-only `ToolModule` with the same lookup arguments `from_workflow_step` uses.
- `ToolModule.output_filter_state` now also takes these formats and returns `OutputFilterState(state, unknown_inputs, declared_extensions)`. It keeps a format only for a non-multiple `data` param that accepts it directly (`datatype.matches_any(input.formats)`, the job's direct-match test). Otherwise the job would convert it, and the input stays unknown. Conversion targets are not resolved.
- `decide_output(..., declared_extensions)` / `_partially_known_state` put a `_DeclaredExtensionDataset(ext)` stand-in in place of `UNKNOWN_VALUE`. It subclasses `_UnknownValue`, so any other attribute, comparison, `str` or `hasattr` raises `_UnknownValueRead`. `bool()` is True, like `is not None`: identity can't be intercepted, and the upstream is never null, so the input does exist.
- Editor: `get_all_outputs` computes the formats lazily from the step the module was built from (`from_workflow_step` keeps it).
- Invocation: `ToolModule.execute` → `execute(step_declared_extensions=...)` → `WorkflowStepExecutionTracker.declared_extensions` → `plan_implicit_outputs`. The base `ExecutionTracker` has none, so plain tool runs are unchanged.

## What it decides now that the base calls RUNTIME

Filters such as `in.ext == "x"`, `in.ext != "x"`, `in.ext in [...]`, `in.extension == ...`, and `in and in.ext == ...`, on a connected input fed by a fixed-format tool output. In the editor the output is now offered or hidden for good, not offered as maybe-null. For a mapped step the collection is created only for kept outputs, not created and then filled with nulls.

## Failure modes: declared format vs real ext

The editor and the mapping plan decide from the declared format. Each job's own `filter_output` sees the real dataset. Where the two differ:

- The job drops an output whose collection exists: the job fills the element with a skipped null placeholder (`expression.json`). This is the existing #25260 path (`planner.excluded_outputs()` in `tools/actions/__init__.py`).
- The job keeps an output with no collection: `handle_output` creates it anyway as a hidden top-level history dataset in no collection, an orphan. Downstream never sees it.

Both were verified by the API test `test_map_over_output_filtered_on_upstream_ext_that_differs`. It changes the datatype of a finished upstream output from tabular to txt, then reruns with the job cache: a cached job copies `completed_data.extension`. Result: `out_tabular` is `[null, null]` and each job's `out_txt` is a hidden txt dataset in no collection. The baseline version of that test pins the base's RUNTIME behaviour: both collections are created, and the jobs fill them.

How each "lie" plays out:

- `auto`/`_sniff_`/`data`/`input`: excluded, so the input stays unknown. The finish-time ext override (`jobs/__init__.py`) only fires for `auto`/`data`.
- A tool that writes content different from its fixed format: no divergence. Galaxy doesn't re-sniff fixed-format outputs, so the ext stays as declared, though metadata may fail.
- A stored ChangeDatatypeAction: excluded. A run-form ChangeDatatypeAction (`runtime_post_job_actions`) is invisible to the editor, so it diverges as above. It's an immediate action, so jobs see the new ext.
- The user changes the datatype of an intermediate output before the downstream step is scheduled (pause, delay, long scheduling): diverges as above. Workflow inputs are excluded for this reason.
- Job cache copying a changed ext: diverges (the tested case).
- Null upstream elements (when-skipped, filtered): excluded by the no-`when` / no-filter rule. A null in the upstream's own input doesn't matter: the upstream job is still created with the declared ext.

Normally downstream jobs are created while the upstream jobs are still queued, so the HDA ext is the declared one. Divergence needs one of the cases above.

## Extra complexity

- Following connections: one function looks up the upstream tool and checks the rules above (about 45 lines). The editor and invocation both call it on the stored `WorkflowStep` and its connections, never on datasets, so they agree.
- The planner keeps these inputs in `unknown_inputs`, so `_replace_data_inputs_with_job_datasets` still skips them. The stand-in, not the real HDA, answers `ext`.
- `build_module` and other `from_dict` callers (the client refreshing a step after a parameter change) have no connections. They fall back to the base behaviour, all dataset inputs unknown, so they offer a superset until reload. The base already behaves this way for data inputs.

## Tests

- Unit `test/unit/app/tools/test_output_filter_decisions.py`: 62 passed. New tests cover declared-ext decisions, reads that stay RUNTIME, existence, and `fixed_output_format` over 12 output shapes.
- `test/unit/workflows` + `test/unit/app/tools/test_execution.py`: 458 passed, 1 skipped.
- API, new (`test_workflows.py`; tool `test/functional/tools/fixed_format_outputs.xml`):
  - `test_export_editor_outputs_filtered_on_upstream_ext` covers 7 consumers. Two are decided now: tabular → `[out_tabular]`, txt → `[out_txt]`. Five stay RUNTIME: format_source, workflow input, needs conversion, filtered upstream, ChangeDatatype.
  - `test_map_over_output_filtered_on_upstream_ext` checks that the editor outputs equal the invocation's collections.
  - `..._that_differs`: the failure mode above.

  All 3 passed at baseline and after the change.
- API, broader: `test_workflows.py -k "filter or cached_job or change_datatype or editor"`, all passed. In the same run, the `test_tools.py` part died of a sqlite "disk I/O error" (environment). Rerunning `test_tools.py -k output_filter` gave 6 passed.
- ruff/black/isort clean. Compared with the parent, mypy reports no new errors in the changed files.

## Open questions

- Should a filtered upstream output count when its own filters are statically KEEP? That needs the upstream step's filter state, so it is excluded for now. It could matter for tools whose main output carries a filter.
- Resolving conversion targets (`find_conversion_destination_for_dataset_by_extensions`) would decide the converted ext the way the job does. Not done, to keep it simple.
- `bool(stand-in)` is True, a small widening beyond "only ext". Revert it if reviewers want only `ext` known.
- Should the orphan dataset (job keeps an output with no collection) be suppressed or turned into an error? That predates this branch (#25451 proposal table), but this add-on is a new way to reach it.
- Does the client need connections in `build_module` so that refreshed steps agree with the saved workflow?

## Affected IWC workflows and tools

A subagent did this research. It scanned the tool XML on the main branches of the toolshed source repos used by IWC (tools-iuc, devteam, galaxyp, bgruening, RECETOX, goeckslab, compchem and others), plus Galaxy's built-in tools. It looked for `<filter>`s that read `.ext`, `.extension` or `.datatype`, and matched the hits against the tool ids in every IWC `.ga`, subworkflows included.

- **dada2_paired, step 16, `dada2_removeBimeraDenovo` 1.38.0+galaxy1.** This is the only IWC step with such a filter, and the add-on decides it.
  - The `unqs` input accepts `dada2_dada,dada2_mergepairs,dada2_sequencetable` directly. It is connected only to step 15, `dada2_makeSequenceTable`, whose output `stable` is declared `format="dada2_sequencetable"` with no filter, `format_source`, `change_format` or actions. Step 15 has no `when` and no post job actions.
  - Now `stable_sequencetable` is offered. It is a workflow output and feeds steps 17 (`seqCounts`) and 18 (`assignTaxonomyAddspecies`). `stable_uniques` and `stable_mergepairs` are hidden; nothing consumes them.
  - Neither step maps, so in this workflow only the editor changes. The base offered all three outputs as maybe-null.
- **No IWC case stays RUNTIME for reading another attribute.** No IWC tool filter reads `.metadata`, `.name` or `.datatype` of an input.
- **Tools with `.ext` filters that IWC doesn't use** (main branch):
  - tools-iuc: squidpy_graph, liana, dnaapler, ampligone, `cshl_fastq_to_fasta` (`input.ext.endswith('.gz')`), and 7 mothur tools;
  - compchem: rmsd_clustering;
  - bgruening: imagemagick/graphicsmagick convert, kraken_binarize.

Caveats:
- It scanned tool main branches, not the versions IWC pins.
- `yguitton/metams_runGC` couldn't be found.
- Its scripts and hit lists are in the session scratchpad, not kept.
