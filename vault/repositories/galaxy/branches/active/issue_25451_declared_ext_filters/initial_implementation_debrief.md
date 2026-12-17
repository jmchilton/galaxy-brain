Run via Claude Opus 5.5 at low effort.

# Initial implementation debrief: declared-ext output filters (#25451 add-on A)

Branch `issue_25451_declared_ext_filters`, on the parent `issue_25451_runtime_output_filters` at `df8c93e6472`. Commits (not pushed):

- `50b28e8407f` Baseline tests for output filters on the datatype of an upstream output
- `0dbf41feebb` Decide output filters on a connected dataset's datatype from the upstream's declared format
- `7c48f449c26` Tighten declared-ext output filters after review (see "Addressed after review")

## What was built

A connected `data` input whose dataset datatype the workflow fixes is no longer fully unknown to output filters. Its `ext` (and `extension`) are known. Any other read still makes the filter RUNTIME.

- `fixed_output_format(output)` (`lib/galaxy/tools/output_planning.py`, next to `determine_output_format`, which it mirrors; the two cross-reference each other and the job-finish ext logic) returns the format every dataset of a tool output is created with, or None. It returns None for:
  - a non-`ToolOutput` output (collections, parameter outputs);
  - expression-tool data outputs (`from`): `ExpressionTool.exec_after_process` copies the input's ext into them;
  - `format_source`, any `change_format`, or a format `<action>` (reuses `_actions_can_change_format`);
  - `<discover_datasets assign_primary_output="true">`;
  - formats `input`, `data`, `auto` and `_sniff_`.

  The legacy default collector on every `<data>` doesn't count.
- `step_input_declared_formats(trans, step)` (`lib/galaxy/workflow/modules.py`) maps each connected input to its upstream's fixed format. It applies only when the input:
  - has exactly one connection and no step default;
  - comes from a tool step with no `when`;
  - comes from a non-expression tool;
  - comes from an output with no `<filter>`, so the output is never null;
  - has no ChangeDatatypeAction on the upstream step for that output, or with no output name (which applies to all outputs). During invocation, ChangeDatatypeActions given in the run form (`runtime_post_job_actions` on the upstream module) count too. The editor can't see those, so the step then creates a superset of the collections, the safe direction.

  It finds the upstream tool from the injected `step.module` during invocation. Otherwise it builds a view-only `ToolModule` with `ToolModule.tool_kwds_for_step`, which `from_workflow_step` also uses.
- `ToolModule.output_filter_state` now also takes these formats and returns `OutputFilterState(state, unknown_inputs, declared_extensions)`. It keeps a format only for a non-multiple `data` param that accepts it directly (`datatype.matches_any(input.formats)`, the job's direct-match test). Otherwise the job would convert it, and the input stays unknown. Conversion targets are not resolved.
- `decide_output(..., declared_extensions)` / `_partially_known_state` put a `_DeclaredExtensionDataset(ext)` stand-in in place of `UNKNOWN_VALUE`. It subclasses `_UnknownValue`, so any other attribute, comparison, `hash` (and so `in {...}`), `str` or `hasattr` raises `_UnknownValueRead`. `bool()` is True, like `is not None`: identity can't be intercepted, and the upstream is never null, so the input does exist.
- One entry point, `ToolModule.input_declared_formats()`, computes the formats lazily from the step the module was built from (`from_workflow_step` keeps it). It skips the work when no output of the tool has a filter.
- Editor: `get_all_outputs` calls it.
- Invocation: the injected module is built from the step it executes, so `ToolModule.execute` calls the same method → `execute(step_declared_extensions=...)` → `WorkflowStepExecutionTracker.declared_extensions` → `plan_implicit_outputs`. The base `ExecutionTracker` has none, so plain tool runs are unchanged.

## What it decides now that the base calls RUNTIME

Filters such as `in.ext == "x"`, `in.ext != "x"`, `in.ext in [...]`, `in.extension == ...`, and `in and in.ext == ...`, on a connected input fed by a fixed-format tool output. In the editor the output is now offered or hidden for good, not offered as maybe-null. For a mapped step the collection is created only for kept outputs, not created and then filled with nulls.

## Failure modes: declared format vs real ext

The editor and the mapping plan decide from the declared format. Each job's own `filter_output` sees the real dataset. Where the two differ:

- The job drops an output whose collection exists: the job fills the element with a skipped null placeholder (`expression.json`). This is the existing #25260 path (`planner.excluded_outputs()` in `tools/actions/__init__.py`).
- The job keeps an output with no collection: `handle_output` creates it anyway as a hidden top-level history dataset in no collection, an orphan. Downstream never sees it.

Both were verified by the API test `test_map_over_output_filtered_on_upstream_ext_that_differs`. It changes the datatype of a finished upstream output from tabular to txt, then reruns with the job cache: a cached job copies `completed_data.extension`. Result: `out_tabular` is `[null, null]` and each job's `out_txt` is a hidden txt dataset in no collection. The baseline version of that test pins the base's RUNTIME behaviour: both collections are created, and the jobs fill them.

How each "lie" plays out:

- `auto`/`_sniff_`/`data`/`input`: excluded, so the input stays unknown. `JobWrapper._finish_dataset` only replaces those.
- Tool-provided metadata: a tool's `galaxy.json` can set `ext` on any output (`lib/galaxy/metadata/set_metadata.py:562-563`). This can't be detected statically. It matters only when the upstream job finished before the downstream job was created; then it diverges as above.
- Expression tools: excluded, because they copy the ext of the dataset they select.
- A tool that writes content different from its fixed format: no divergence. Galaxy doesn't re-sniff fixed-format outputs, so the ext stays as declared, though metadata may fail.
- A stored ChangeDatatypeAction, named or unnamed: excluded. A run-form ChangeDatatypeAction (`runtime_post_job_actions`) is excluded when invoking. The editor can't see it, so for a mapped step it offers fewer outputs than the step creates; the extra collections fill with the job's decisions.
- The user changes the datatype of an intermediate output before the downstream step is scheduled (pause, delay, long scheduling): diverges as above. Workflow inputs are excluded for this reason.
- Job cache copying a changed ext: diverges (the tested case).
- Null upstream elements (when-skipped, filtered): excluded by the no-`when` / no-filter rule. A null in the upstream's own input doesn't matter: the upstream job is still created with the declared ext.
- A subworkflow skipped by its conditional `when`: upstream steps inside it have no `when` of their own, but their jobs are skipped, and their outputs become `expression.json` nulls. The downstream step decides from the declared format anyway. The effect is cosmetic: null placeholders, plus hidden skipped orphan datasets.

Normally downstream jobs are created while the upstream jobs are still queued, so the HDA ext is the declared one. Divergence needs one of the cases above.

## Extra complexity

- Following connections: one function looks up the upstream tool and checks the rules above (about 45 lines). The editor and invocation both call it on the stored `WorkflowStep` and its connections, never on datasets, so they agree.
- The planner keeps these inputs in `unknown_inputs`, so `_replace_data_inputs_with_job_datasets` still skips them. The stand-in, not the real HDA, answers `ext`.
- `build_module` and other `from_dict` callers have no connections (M2 below). They fall back to the base behaviour, all dataset inputs unknown, so they offer a superset until reload.
- The workflow refactor API (L3, read, not tested). `refactor/execute.py:_patch_step` runs for `upgrade_tool`, `upgrade_all_steps` and planemo autoupdate. It builds step modules through `_inject` → `module_factory.from_workflow_step`, so its `get_all_outputs()` uses the declared formats. On upgrade it therefore force-drops connections from (`connection_drop_forced`), and deletes workflow outputs on (`workflow_output_drop_forced`), outputs this rule decides DROP. Those outputs wouldn't be created anyway, unless the datatype diverges. The base already does this for its own statically-DROP outputs; A widens that set.

## Tests

- Unit `test/unit/app/tools/test_output_filter_decisions.py`: 64 passed after review. New tests cover declared-ext decisions, reads that stay RUNTIME (including `in {...}`), existence, and `fixed_output_format` over 13 output shapes (including an expression `from` output).
- `test/unit/workflows`, `test_execution.py`, `test_actions.py` and the file above: 485 passed, 1 skipped after review.
- API, new (`test_workflows.py`; tool `test/functional/tools/fixed_format_outputs.xml`):
  - `test_export_editor_outputs_filtered_on_upstream_ext` covers 8 consumers. Two are decided now: tabular → `[out_tabular]`, txt → `[out_txt]`. Six stay RUNTIME: format_source, workflow input, needs conversion, filtered upstream, named ChangeDatatype, unnamed ChangeDatatype. The unnamed case was added after review; it fails with the old `output_name ==` check.
  - `test_map_over_output_filtered_on_upstream_ext` checks that the editor outputs equal the invocation's collections.
  - `..._that_differs`: the failure mode above. Its comment says it pins a known limitation, not desired behaviour.

  All 3 passed at baseline and after the change.
- API, broader, after review: `test_workflows.py -k "filter or cached_job or change_datatype or editor or refactor"` gave 74 passed. The 3 new API tests also pass after review. Before review, the same run without `refactor` also passed. In that earlier run, the `test_tools.py` part died of a sqlite "disk I/O error" (environment). Rerunning `test_tools.py -k output_filter` gave 6 passed.
- ruff/black/isort clean. Compared with the parent, mypy reports no new errors in the changed files, also after review.

## Addressed after review

In `7c48f449c26`:
- M1: unnamed ChangeDatatypeAction (`output_name == ""`, all outputs) excluded. Added to the editor API test.
- L1: expression-tool outputs excluded, both in `fixed_output_format` (`from`) and by `tool_type == "expression"`.
- L2: hashing the stand-in raises `_UnknownValueRead` (RUNTIME), so `input in {...}` is no longer KEEP via a TypeError. This was done on `_UnknownValue`, so it applies to both stand-ins.
- L4: declared formats are computed only when some tool output has a filter, for both the editor and execute (one entry point).
- L5: run-form ChangeDatatypeActions on the upstream step count during invocation.
- Abstraction:
  - `fixed_output_format` moved to `output_planning.py`, next to `determine_output_format`. It reuses `_actions_can_change_format` and `RUNTIME_FORMATS`.
  - It cross-references `determine_output_format` and `JobWrapper._finish_dataset`, in both directions.
  - The tool lookup is shared with `from_workflow_step` through `ToolModule.tool_kwds_for_step`.
  - `execute` uses `input_declared_formats()`.
- Debrief corrected: tool-provided metadata (`galaxy.json`) can set `ext` on any output, not only `auto`/`data`.
- Documented only: the subworkflow `when` case, L3 (refactor), M2 (build_module), and value vs complexity.

## Open questions

- Should a filtered upstream output count when its own filters are statically KEEP? That needs the upstream step's filter state, so it is excluded for now. It could matter for tools whose main output carries a filter.
- Resolving conversion targets (`find_conversion_destination_for_dataset_by_extensions`) would decide the converted ext the way the job does. Not done, to keep it simple.
- `bool(stand-in)` is True, a small widening beyond "only ext". Revert it if reviewers want only `ext` known.
- Should the orphan dataset (job keeps an output with no collection) be suppressed or turned into an error? That predates this branch (#25451 proposal table), but this add-on is a new way to reach it.
- M2, the editor after a form edit: `build_module` (FormTool.vue) sends no connections. After any form edit `removeBimeraDenovo` shows all 3 outputs again; after save and reload, 1. The base branch is being changed to send `input_connections` in `build_module` and refresh outputs when connections change. That payload carries only `{id, output_name}` per connection, not upstream step or tool identity. On top of that, A needs one of:
  - Have each output in `get_all_outputs` report its fixed datatype, computed server-side from the tool output plus the step's `when`, PJAs and filters. The client then sends it with each connection, and `from_dict` maps input name → datatype. This is the simplest option, and it keeps the rules on the server.
  - Send the upstream step's tool id/version/uuid, `when` presence and ChangeDatatype PJAs per connection, and resolve server-side with `step_input_declared_formats`-like logic over dicts.
  - Resolve upstream steps from the connection's step id against the stored workflow. This is wrong for unsaved edits.

  With any of these, the client must also refresh downstream steps when an upstream step's tool version, PJAs or `when` change.
- Value vs complexity: the reviewer judged the benefit marginal. Only one IWC step is affected; it is unmapped, so the effect is editor-only. Against that: about 120 lines of non-test code, a new stand-in class, a second path for looking up tools, failure modes that end in orphan datasets, and the M2 client work to be fully consistent. John decides.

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

## Rebased onto the re-scoped parent

On 2026-12-17 the branch was rebased with `git rebase --onto issue_25451_runtime_output_filters df8c93e6472`. The parent was at `a54ca1db46b`. The branch was not pushed. The commits keep their order:

- `741942e955b` Baseline tests for output filters on the datatype of an upstream output (applied cleanly)
- `1b3df476f28` Decide output filters on a connected dataset's datatype from the upstream's declared format
- `75696b0eb2a` Tighten declared-ext output filters after review

Conflicts and how they were resolved:

- `modules.py`: the parent had turned `ToolModule.output_filter_state` into a module-level `output_filter_state(tool_inputs, state_inputs, given_at_runtime, parameter_defaults)`. A's declared formats now go into that function too, through two new arguments, `declared_formats` and `datatypes_registry` (the registry was `self.trans.app.datatypes_registry` on the method). It returns `OutputFilterState(state, unknown_inputs, declared_extensions)`.
  - Parameter step defaults are checked first. A declared format applies only to dataset inputs, and `step_input_declared_formats` already skips inputs with a step default, so the two don't overlap.
  - `get_all_outputs` and `execute` pass both `step_parameter_defaults(...)` and `input_declared_formats()`.
  - `ToolModule.__init__` and `from_workflow_step` keep both `unconnected_step_defaults` and `_workflow_step`.
- `input_declared_formats` reuses the parent's `outputs_depend_on_connections()` instead of its own `has_filters` check, which tested the same thing.
- `fixed_output_format` now calls the parent's `_actions_change_format(output)`, which does the same as A's `output.actions and _actions_can_change_format(output.actions)`.
- `execute.py`: the parent's `decision = decide_output(...)`, used for `elements_may_be_null`, now also gets `self.declared_extensions`.
- `execution_helpers.py`: the parent's `Iterator` import and typed `case_inputs` are kept alongside A's `declared_extensions` threading.
- `test_output_filter_decisions.py`:
  - A's tests use the parent's `_decide(*filters, unknown_inputs=...)` helper, which now also takes `declared_extensions`.
  - The parent's step helpers read the result as an `OutputFilterState`.
  - The parent had removed the old `filter_output` test, and it stays removed.

Refresh path: `_refresh_tool_step_outputs` and form edits build the module with `from_dict`, which never sets `_workflow_step`. `input_declared_formats()` therefore returns `{}`, dataset inputs stay unknown, and the refresh offers a superset of the outputs without crashing. This is read from the code. No test pins it for an upstream with a fixed format. `outputs_depend_on_connections` is still correct.

Since the parent now refreshes a step whenever its connections change, the editor switches more often between what A decides on load and the superset that M2 gives.

Tests after the rebase:

- Unit: `test_output_filter_decisions.py`, `test/unit/workflows/` and `test_tool_action_outputs.py` gave 494 passed, 1 skipped.
- API: `test_workflows.py -k "upstream_ext or filter or default or editor"` plus `test_workflow_build_module.py` gave 82 passed. The 3 baseline API tests (`-k upstream_ext`) also pass at `741942e955b` on the parent.
- Lint: ruff, black and isort are clean.
- mypy (from `lib/`, on the changed files): the only error is an existing one in `managers/notification.py`.

### Rebased again onto the parent's baseline refactor (`cb06441fb44`)

On 2026-12-17 the branch was rebased with `git rebase --onto cb06441fb44 a54ca1db46b`, after the parent's thermo-nuclear review renames and baseline refactor. It was not pushed. New head `7b97a4d5ed2`:

- `c3419d7e069` Baseline tests for output filters on the datatype of an upstream output (applied cleanly)
- `a6f1744fd8f` Decide output filters on a connected dataset's datatype from the upstream's declared format
- `7b97a4d5ed2` Tighten declared-ext output filters after review

How the conflicts were resolved:

- **`modules.py`**
  - The declared formats now go through the parent's `ToolModule._output_filter_state`, as the thermo review suggested. It passes `self.input_declared_formats()` and the datatypes registry to `output_filter_state` and returns the whole `OutputFilterState`. The signature of `output_filter_state` keeps A's two extra arguments.
  - `get_all_outputs` uses the parent's `_outputs_filters_drop()` unchanged. `decide_outputs(tool, *self._output_filter_state(...))` now spreads three fields.
  - `_step_unknown_inputs(trans, step)` now returns the unknown inputs and the declared extensions. `execute` takes both before calling the tool's `execute`, inside the same `try` as before, and only when mapping over, like the parent.
  - A's own stored-state block in `execute`, and `step_inputs_given_at_runtime`, are gone. `from_workflow_step` keeps the parent's `connected_input_names` and `step_input_defaults` and sets `_workflow_step`.
- **`execution_helpers.py`**: `_filter_namespace`, `decide_output` and `decide_outputs` take `declared_extensions`. `_UnknownValue` keeps the parent's unreadable `__repr__` and `__format__`, plus A's `__hash__ = _unknown`.
- **`execute.py`**: the parent's `decide_outputs(...)` call gets `self.declared_extensions`.
- **`test_output_filter_decisions.py`**: A's tests stay in `TestOutputFilterDecisions`, ahead of the parent's `TestDecideOutputs`. `test_numeric_text_step_default_is_read_as_jobs_get_it` was dropped, because the parent removed it in `28b77ab77f5` (the API tests cover it).

Tests at `7b97a4d5ed2`:

- Unit: `test_output_filter_decisions.py`, `test/unit/workflows/` and `test_tool_action_outputs.py` gave 501 passed, 1 skipped.
- API: `test_workflows.py -k "upstream_ext or filter or default or editor"` gave 79 passed. The whole of `test_workflow_build_module.py` gave 16 passed.
- ruff, black and isort are clean. mypy from `lib/` shows only the existing `managers/notification.py` error.
