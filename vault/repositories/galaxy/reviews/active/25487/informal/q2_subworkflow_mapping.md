# Q2 - Loops (#25487) vs subworkflow mapping (#23676), and editor/runtime consistency

Informal design research, read-only. No tests run. Sources:

- **PR wt** = `~/projects/worktrees/galaxy/pr/25487` @ `5dd764559155` (merge-base with dev `0ef487ad97c7`)
- **SM wt** = `~/projects/worktrees/galaxy/branch/subworkflow_mapping` @ `ba15c856c42` (merge-base with dev `38dc259318cb`)
- Standing record `vault/agents/gx_standing/standing_branches/subworkflow_mapping/index.md`, branch record `vault/repositories/galaxy/branches/active/subworkflow_mapping/`, PR #23676 description.

## Verdict

**(a) Syntax: independent. Semantics: mostly independent, with one narrow but real interaction and one design-level contradiction.**

- The loop PR does not touch the matching layer (`matching.py`, `structure.py`, `map_over.py`) that is the core of #23676. It consumes `plan_map_over` as a black box and reads only `.structure`, `.slice_collections()` and `.when_values`.
- A mapped loop does **not** use the existing mapped-subworkflow mechanism at all. It runs the body **unmapped, once per sample per round**, and assembles the mapped output collection itself. So a mapped loop step already has the callable/black-box semantics #23676 is trying to give plain subworkflows - by a second, separate implementation.
- That is the contradiction: SM's semantics doc declares "one child invocation is the permanent execution model... it does not clone the child invocation once per input element". Loops keep one invocation *row* but clone the body's step records per sample x round and fake element identifiers on datasets. Two execution models for "map a subworkflow" would coexist.
- Narrow interaction: loop steps *inside* a mapped ordinary subworkflow, and ordinary mapped subworkflows *inside* a loop body, go through the code #23676 rewrites. Loop outputs bypass `set_step_outputs`, so under #23676 they would carry no axis lineage (details below).
- Textual: a trial merge conflicts in `modules.py` (2 hunks), `run.py` (7, 3 of which are SM-vs-dev already), `model/__init__.py` (1), 2 unit test files. Both add an alembic revision and a column on `workflow_invocation_step`.

**(b) Editor vs runtime: yes, loops add new divergences - a smaller, different one than #23676's.** The editor has no model of loop output shape. `last_iteration` happens to agree with the editor; `all_iterations` is off by one `list` rank everywhere; feedback type compatibility is checked only at run time; a never-run loop yields null where the editor says non-optional.

**Sequencing recommendation:** loops need not wait for #23676 to land, but should not merge before (1) the editor models `all_iterations` output types (or `all_iterations` is deferred), and (2) the "second execution model" question is decided on purpose. If #23676 lands later, it must add axis lineage to loop outputs; that is a small, well-defined task as long as a test pins it now. Details in "Sequencing".

## What #23676 is (confirmed from the record)

Confirmed, as the coordinator understood it:

- Editor assumes every step in a mapped-over subworkflow is mapped over the subworkflow step's input shape (black box). Backend only maps steps that the mapped input actually reaches (#23676 description).
- Mechanism on dev: `plan_map_over` ends `return collection_info or progress.subworkflow_collection_info` (PR wt `lib/galaxy/workflow/map_over.py:53`, same on dev). A child step gets either its own local mapping or the parent's wholesale; "inherited x local" has no representation.
- SM replaces this with ordered **axes** + per-input **bindings**, composes inherited-then-local (SM wt `lib/galaxy/workflow/map_over.py:78-168`), shapes pass-through outputs (`shape_passthrough_output`, `modules.py:1078`), persists per-output axis lineage in a new `workflow_invocation_step.output_mapping` column (`model/__init__.py:10840`) and recovers it in two phases (`run.py:487-502`).
- Status: draft, `author_work`, conflicts with dev, John: "I just don't understand this PR". Foundation slice `mapping_axes_model` is the PR-to-be; not merged.
- Related client-only slice `editor_subworkflow_map_over_tests` (terminals tests + `collection_type` fallback fix) targets `release_26.2`; no overlap with the loop PR beyond auto-merging `terminals.test.ts`.

## (a) Where the two touch

### Verified facts

| Area | Loop PR | SM branch | Relationship |
|---|---|---|---|
| `matching.py`, `structure.py`, `map_over.py` | untouched (no diff vs merge-base) | core rewrite (+789, +81, +869) | disjoint |
| `SubWorkflowModule.execute` head | after `plan_map_over`, `if step.loop: progress.execute_loop(...); return` (PR wt `modules.py:1239-1256`) | unchanged | loop exits before the code SM changes |
| `SubWorkflowModule.execute` tail | extracted to `subworkflow_step_outputs()` (`modules.py:970`) | wraps each output in `shape_passthrough_output`, adds `collect_output_mapping_axes` (SM wt `modules.py:1070-1088`) | **conflict**, mechanical-to-moderate |
| `WorkflowProgress.set_step_outputs` | body changed for `loop_scope`; new sibling `add_step_outputs` (`run.py:879,916`) | new kwargs `collection_info`, `output_mapping_axes`; writes `invocation_step.output_mapping` (SM wt `run.py:738-760`) | **conflict + semantic gap** (see below) |
| `remaining_steps` / recover | new `_remaining_steps_of_round` calling `_recover_mapping` in step order (`run.py:565-594`) | two-phase: all `recover_outputs`, then `recover_mapping` topologically (SM wt `run.py:487-502`) | **conflict**; SM's ordering must be replicated in the per-round path |
| `subworkflow_progress` | adds `input_overrides`, `value_from_values`, `loop_scope`, `jobs_per_scheduling_iteration` | adds `inherited_input_axes` computed from bindings (SM wt `run.py:945-965`) | conflict, mechanical |
| `workflow_invocation_step` | `loop_round_id` FK + new table, revision `4f0d1c9be7a3` (down `ee1d1a3bdc65`) | `output_mapping` JSON, revision `8d1f0c7a4b2e` | conflict in model; alembic heads need re-chaining |
| `PickValueModule` | moves `_is_null_or_skipped` to module function | rewrites mapped output creation over the full mapping structure | auto-merges |
| Client | `terminals.ts` 21 changed lines (optional flag, parameter port types), `workflowStepStore.ts`, loop form | tests + fixture only | no source overlap |

Trial merge (`git merge-tree --write-tree 5dd764559155 ba15c856c42`, nothing written to either worktree): conflicts in `lib/galaxy/model/__init__.py`, `lib/galaxy/workflow/modules.py`, `lib/galaxy/workflow/run.py`, `test/unit/workflows/test_modules.py`, `test/unit/workflows/test_workflow_progress.py`. Baseline SM-vs-dev already conflicts in `run.py` (3 hunks) and the two test files, so the loop PR adds 4 `run.py` hunks, 2 `modules.py` hunks and the model hunk.

### How a mapped loop actually runs (verified by reading)

- Parameter inputs of a loop step are recast as non-multiple dataset inputs so a list of `expression.json` values maps over them (PR wt `modules.py:1239-1250`), then `plan_map_over` is called normally.
- `LoopRun._samples` turns `collection_info.slice_collections()` + `_leaf_paths(collection_info.structure)` into one `LoopSample` per leaf (PR wt `loop_run.py:273-284`).
- Each round is scheduled with `loop_round_invoker`, which builds the body's `WorkflowProgress` with `input_overrides` (the sample's element) and **no** `subworkflow_collection_info` (PR wt `run.py:1135-1164`, `loop_run.py:420-440`). The body therefore sees scalars; nothing inside is mapped over the sample axis.
- Each round creates its own `WorkflowInvocationStep` rows for every body step, tagged with `loop_round` (PR wt `run.py:284-292`). No `ImplicitCollectionJobs` across samples.
- To make tools see an element identifier, `replacement_for_connection` sets `replacement.element_identifier = ...` on the HDA and removes it after the step (PR wt `run.py:627-641, 747-752`). This is a hand-rolled imitation of what map-over gives for free.
- The loop builds the mapped output collections itself: `mapped_collection(structure, elements, element_type)` creates `DatasetCollection`/`DatasetCollectionElement` rows directly (PR wt `loop.py:371-396`), not via `dataset_collection_manager` precreation. HDCAs carry no implicit-collection provenance (`grep implicit loop.py loop_run.py` is empty).
- Step outputs are written with `self.progress.outputs[self.step.id] = outputs` and `progress.add_step_outputs(...)` (PR wt `loop_run.py:190, 707, 831, 870`), not `set_step_outputs`.

### Consequences

1. **Mapped loop steps already behave like SM's "callable boundary".** A body step with no dependency on the mapped input still runs per sample; a pass-through of a shared collection `B` comes out as `<map>:B` (`_record_others`, PR wt `loop_run.py:849-871`); the loop_in_mapped_subworkflow fixture pins "a loop fed only a shared int still runs per element" (PR wt `lib/galaxy_test/workflow/loop_in_mapped_subworkflow.gxwf.yml:52-58`, tests expect a 2-element list). Good news for the editor's model; it also means that on dev, **adding `loop:` to a mapped subworkflow step can change its output shapes** relative to the same step without a loop (inference: follows from the dev fall-through at `map_over.py:53` vs the per-sample path; not run).
2. **Contradiction with SM's stated permanent model.** SM wt `doc/source/dev/collection_semantics.md:1161-1165`: "Mapping the call establishes ordered mapping axes for the whole child workflow; it does not clone the child invocation once per input element. **One child invocation is the permanent execution model.** The jobs scheduled inside that invocation carry element cardinality and provenance." Loop rounds are exactly per-element clones of the body's step records (inside one invocation row), and the jobs do not carry cardinality - identifiers are patched on. Per-sample independence (ragged round counts, a failed sample not stopping others) is the reason, and probably cannot be expressed as one mapped pass. But this should be an explicit decision, not an accident: it makes "loop with one round" a different executor than "mapped subworkflow".
3. **Axis lineage gap under SM (inference, strong).** In SM, a child step recognises an inherited axis by asking `progress.mapping_axes_for_output(source_step, output)` (SM wt `map_over.py:656-670`), which is filled only by `set_step_outputs(collection_info=... / output_mapping_axes=...)` (SM wt `run.py:738-760`). Loop outputs never go through that. So with both merged, in `loop_in_mapped_subworkflow.gxwf.yml` the `after` step consuming `loop/o1` would see an untagged `list` -> treated as a new local axis -> composed with the inherited axis as a cross product (`list:list`, 4 jobs) rather than zipped (`list`, 2 jobs). The fix is small (loop records `collection_info.mapping_axes` for its outputs) but someone has to know to do it; the existing fixture would catch it.
4. **Identity check is fragile.** `inherited = self.collection_info is self.progress.subworkflow_collection_info` (PR wt `loop_run.py:280`). SM returns `inherited_collection_info.without_bindings()` or a composed object, never the same instance (SM wt `map_over.py:129-144`). Under SM this is always False; `elements` then come from the slice dict. Probably harmless because bindings are stripped, but it is behaviour-by-accident and should become an explicit property.
5. **Structure meaning changes.** Loop reads `collection_info.structure` for output shape. On dev that is the local linked structure; in SM it is the cross product of all axes (SM wt `matching.py:576-581`). So for a loop step inside a mapped subworkflow that also has a local collection, output type changes from `local[...]` to `inherited:local[...]` when SM lands - the intended SM change, but it reaches loops automatically, untested.
6. **Third/fourth collection builder.** "Build a collection in the mapping structure from per-leaf values" now exists in the loop (`loop.py:371`), SM's `shape_passthrough_output.build_elements` (SM wt `map_over.py:888`), SM's PickValue `_create_mapped_output_collection` (SM wt `modules.py:2513`), plus the normal implicit-collection precreation. Worth one shared helper regardless of order.

### Which is it - complex or not?

- **Syntax:** not affected. `loop:`, `when`, `outputMethod` do not depend on #23676 in any way.
- **Semantics of an unmapped loop, or a mapped loop at top level:** not affected. The loop owns its mapping end to end.
- **Semantics of loop-inside-mapped-subworkflow and mapped-subworkflow-inside-loop-body:** affected, in a bounded way (items 3-5). This is the multiplicative corner. The PR already ships fixtures for the first (`loop_in_mapped_subworkflow`), none found for a mapped ordinary subworkflow inside a loop body mixing inherited and local collections.
- **Architecture:** affected. Two mapping executors (item 2) is the long-term cost, larger than any merge conflict.

## (b) Editor vs runtime for loops

### What the editor knows

- A loop is step-level data (`step.loop`, `step.when`) edited by a form (`client/src/components/Workflow/Editor/Forms/FormLoop.vue`, `modules/loop.ts`). Feedback rules are dropdowns of output names, **not connections**, so none of `terminals.ts`' `canAccept`/map-over logic sees them.
- The whole `terminals.ts` diff for loops: (1) `outputsAreConditional` - a loop step's outputs are not optional (PR wt `terminals.ts:757`, `workflowStepStore.ts:145-147`); (2) ports for names read by the loop condition accept boolean/integer/float/text (`workflowStepStore.ts:546-558`); (3) parameter inputs accept `expression.json` datasets, and a list of them maps over (`terminals.ts:597-609`, all steps, not loop-specific).
- Nothing reads `output_method`: `grep all_iterations|output_method client/src` hits only `FormLoop.vue`, `loop.ts` and tests. `SubWorkflowModule.get_all_outputs` is unchanged (PR wt `modules.py:1161`), so a loop step's output terminals are the body's declared outputs.

### Comparison

| Case | Runtime (verified in code + fixtures) | Editor | Agree? |
|---|---|---|---|
| `last_iteration`, not mapped, dataset output | dataset | dataset | yes |
| `last_iteration`, not mapped, collection `T` | `T` (last round's HDCA) | `T` | yes |
| `last_iteration`, mapped over `M` | `M` (datasets) / `M:T` (`loop_run.py:826-829, 868`); fixture `loop_mapped` `last` = `list` | step map-over `M` applied to outputs | yes |
| `all_iterations`, not mapped, dataset output | **`list`**, identifiers `"0","1",..` (`loop.py:357-367`); fixture `loop_all_iterations` `all` = `list` x3 | dataset | **no** |
| `all_iterations`, not mapped, collection `T` | **`list:T`** | `T` | **no** |
| `all_iterations`, mapped over `M` | **`M:list[:T]`** - map axis outer, rounds inner (`loop.py:371-383`, `loop_run.py:694-698`); fixture `loop_mapped` `all` = `list:list` | `M[:T]` | **no**, one rank short |
| Step downstream of `all_iterations` output on a data input | mapped over rounds; fixture `loop_all_iterations` `mapped` = `list` | not mapped; its outputs typed as datasets | **no**, error propagates downstream |
| Mapped loop, different round counts per sample | ragged inner lists: a=2, b=1, c=0 elements (`loop_mapped.gxwf-tests.yml:20-37`) | no notion | n/a (fine for `list`, but inner list is not zippable with anything) |
| Loop whose `when` is false before round 0 | `last_iteration`: null `expression.json` (`loop_all_iterations` `last_big: null`; mapped: element `c` null); `all_iterations`: empty list | outputs **non-optional** (`outputsAreConditional` false); test "accepts loop data -> required data" (`terminals.test.ts:572`) | **no**, deliberate (comment at `workflowStepStore.ts:141-144`) |
| Feedback output -> input kind (dataset vs collection) | run-time failure in `check_feedback` (`loop.py:505-529`) | no check (`loop.ts:170-275` checks names, defaults, expressions only) | runtime only |
| Feedback collection type / identifiers | run-time: must equal first round's type, identifiers and order (`loop.py:530-548`) | no check | runtime only |
| Feedback datatype (extension) | no check anywhere | no check | neither |
| Feedback parameter type (e.g. int output -> text input) | no check found; only `default` is type-checked at save (`loop.py:286-305`) | `default` type-checked (`loop.ts:117-130, 250-259`) | neither for the fed-back value |
| `all_iterations` + parameter output | refused at save (`loop.py:195-201`) | no check; save fails | server only |
| Mapped loop + non-dataset parameter output, `last_iteration` | run-time failure "has no dataset or collection for it" (`loop_run.py:859-864`) | allowed | runtime only (inference from reading; no test found) |
| Loop condition ports | value read from connections/defaults; collections of `expression.json` map over | port accepts 4 parameter types, or `expression.json` data | yes |
| Unlabelled subworkflow inputs / outputs not listed | server refuses / accepts | warned in form (`loop.ts:52-59, 224-231`) | yes, duplicated by hand |

### Same problem as subworkflow mapping?

Related family, different shape:

- #23676's divergence: editor and runtime both have map-over logic and they disagree on which inner steps are mapped.
- Loops: the mapping axis agrees (better than plain subworkflows, by construction). The divergence is that **the editor has no output-shape logic for loops at all**, and one mode (`all_iterations`) changes the shape. Plus all feedback typing is run-time only, with validation rules re-implemented by hand on both sides (`loop.py` `_validate_loop_step` vs `loop.ts` `loopErrors`, same regex copied) rather than derived from one source.
- Reuse angle: the editor already has a typed-edge abstraction (terminals + `canAccept` + `CollectionTypeDescription`). Modelling a feedback rule as an output-terminal -> input-terminal check on the same step would give dataset/collection kind, collection type and datatype checks at edit time for free, and `all_iterations` is one `append("list")` on the output terminal's collection type (the map-over machinery already prepends). Server-side, `get_all_outputs` could report the wrapped type so the editor, the run form and workflow-output typing all agree.

## Sequencing

1. **Do not gate loops on #23676 landing.** The matching layer is not shared and #23676 has no date. Loops are off by default (`enable_beta_workflow_loop`).
2. **Before loops merge** (cheap, independent of #23676):
   - Editor models `all_iterations` output type (and server `get_all_outputs` agrees), or ship `last_iteration` only first. This is the one place the PR knowingly adds an editor/runtime gap in the #23676 family.
   - Decide and write down the execution-model question (per-sample rounds vs SM's "one invocation, jobs carry cardinality"). If per-sample rounds are accepted for loops, amend SM's semantics doc so it is not contradicted on arrival.
   - Add a fixture for the multiplicative corner not yet pinned: ordinary mapped subworkflow inside a loop body with an extra local collection; loop step inside a mapped subworkflow with a local collection of its own.
   - Replace the `is` identity check (`loop_run.py:280`) with an explicit notion of "inherited only".
3. **Land the client-only slice `editor_subworkflow_map_over_tests` first if convenient** - it pins the editor's subworkflow map-over expectations and conflicts with nothing here.
4. **Whichever of #23676 / loops lands second pays** the `run.py`/`modules.py`/model merge (about 7 loop-specific hunks + alembic re-chain) and must make loop outputs register axis lineage (`set_step_outputs(..., collection_info=...)` or equivalent in `add_step_outputs`). If #23676's foundation slice (`mapping_axes_model`) is close, landing it first is cleaner because the loop then adopts the final `set_step_outputs` signature once; if not, land loops and carry the note.
5. Not recommended: reworking loops to run as a mapped invocation before #23676 exists - that would couple the two for real.

## Verified vs inferred

| Claim | Status |
|---|---|
| Loop PR has no diff in `map_over.py`, `matching.py`, `structure.py` | verified (`git diff --stat`) |
| Loop exits `SubWorkflowModule.execute` right after `plan_map_over` | verified |
| Rounds run with no `subworkflow_collection_info`; per-round step rows | verified |
| Output shapes per mode / mapping | verified in code and in the PR's fixture expectations (not run) |
| Editor has no `output_method` logic; `get_all_outputs` unchanged | verified (grep + diff) |
| Trial-merge conflict list and counts | verified (`git merge-tree`) |
| SM lineage only via `set_step_outputs`; loop bypasses it | verified on each side |
| Resulting cross product for `after` in `loop_in_mapped_subworkflow` under SM | **inference**, not run |
| Adding `loop:` changes shapes of a mapped subworkflow step on dev | **inference** |
| `is` identity check harmless under SM | **inference** |
| Mapped loop + raw parameter output fails at run time | **inference** from `_record_others`; no test found |
| SM per-commit mechanism | from the branch record (subagent reading there, partly unverified) plus my reading of `map_over.py:78-168, 268-382, 600-670` |

## Unresolved questions

- Per-sample rounds a deliberate second executor for mapped subworkflows, or should SM's "one invocation, jobs carry cardinality" hold for loops too?
- `all_iterations`: ship now with editor typing, or defer to a follow-up?
- Round axis innermost-of-map (`M:list:T`) the wanted order? Ragged inner lists acceptable to downstream zip/matching?
- Loop outputs non-optional in editor while a never-run loop yields null - accept, or make optional when `when` can be false at round 0?
- Feedback rules: keep as form dropdowns, or model as terminals to reuse `canAccept`?
- Should fed-back parameter type / datatype be validated at save?
- `mapping_axes_model` near enough to land before loops, or loops first and SM adapts?
- Loop HDCAs without implicit-collection provenance - intended?
- Who owns the shared "collection from mapping structure" helper?
