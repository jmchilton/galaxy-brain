# PR #25487 workflow loops - Q4-Q6: mapping, inner conditionals, pick value

Informal design research for galaxyproject/galaxy#25487 at `5dd764559155` (merge-base `0ef487ad97c7`). Read-only code reading; no tests were run. All `path:line` references are in the PR worktree (`~/projects/worktrees/galaxy/pr/25487`).

Labels used below:

- **Verified** - read directly in code or in a test's expected values.
- **Inferred** - follows from the code path, but no test pins it and it was not executed.
- **Tested / Untested** - whether a test added by the PR covers the behavior.

Test files referred to by short name:

- `loop_*.gxwf.yml` / `loop_*.gxwf-tests.yml` - `lib/galaxy_test/workflow/`
- `test_workflow_loop.py`, `test_workflow_loop_mapped.py` - `test/integration/`
- unit `test_workflow_loop.py` - `test/unit/workflows/`

## Background: how a loop step is scheduled

These facts drive all three answers.

- A loop step plans its map-over with the same planner as every other step (`lib/galaxy/workflow/modules.py:1249`, `lib/galaxy/workflow/map_over.py:32`). What is mapped and what is consumed whole is decided by the subworkflow's declared input types, exactly as for a non-loop subworkflow step.
- After planning, the two paths diverge completely (`modules.py:1250-1255`):
  - **Non-loop mapped subworkflow** (unchanged from dev): one invocation of the subworkflow receives the whole collections plus `subworkflow_collection_info`; inner steps map over them and create implicit collections (`modules.py:1311-1319`).
  - **Loop**: every leaf slice of the map-over is a `LoopSample` (`lib/galaxy/workflow/loop_run.py:273-284`). The body is scheduled once per sample per round with that sample's scalar element as input and no `subworkflow_collection_info` (`loop_run.py:420-432`, `lib/galaxy/workflow/run.py:1135`). Inner steps do not map; they produce single hidden datasets (`run.py:892-894`).
- The loop step's output collections are assembled afterwards by loop code, as raw `model.DatasetCollection` objects that bypass the collection manager (`lib/galaxy/workflow/loop.py:371-396`).
- Tools in the body still see the sample's element identifier, via an attribute set on the HDA for the duration of one step (`run.py:747-752`, `loop_run.py:400-418`).

## Q4. Mapping over a collection and over portions of a collection

**Verdict: mostly consistent, with three undecided design questions and one editor/runtime inconsistency.**

What gets mapped follows Galaxy's normal rules and the output shapes are a natural extension. The open points are: the editor does not know `all_iterations` adds a list level; a loop-carried collection may not change shape; failure isolation holds only for one output method.

### What is mapped

| Connection | Behavior | Evidence | Tested |
|---|---|---|---|
| `list` -> `data` or parameter input | each element is a sample with its own rounds | `loop_mapped.gxwf.yml:25-46` | yes |
| mapped input plus a scalar input | the scalar is broadcast to every sample and round | `loop_mapped.gxwf.yml:26-29` | yes |
| two or more lists | linked (dot product) through `slice_collections` | `test_workflow_loop_mapped.py:64-93`, `:527-584` | yes |
| `list:list` -> `list` input (subcollection mapping) | outer list is mapped; each sample's inner list is wrapped in a hidden HDCA (`loop_run.py:549-571`) | `loop_mapped_identifiers.gxwf.yml:86-112` | yes, `last_iteration` only |
| `list` -> `list` collection input | direct match, not mapped; the body's steps map inside a single sample | `loop_collections.gxwf.yml:24-43` | yes |
| mapped `list` plus a broadcast `list` -> `list` input | mapped per sample; the inner list is consumed whole by each | `test_workflow_loop_mapped.py:972-1030` | yes |
| `list:paired` -> `paired` input | **Inferred** to work like `list:list` -> `list` | - | no; no loop test uses `paired` |
| loop inside a mapped non-loop subworkflow | maps over its own connection, or inherits the subworkflow's slices through the usual fallback (`map_over.py:53`, `loop_run.py:278-284`) | `loop_in_mapped_subworkflow.gxwf.yml` | yes |
| empty list | no rounds, empty output lists | `loop_mapped.gxwf-tests.yml:95-106` | yes |

One implementation detail: a parameter input of a loop step is described to the planner as a dataset input so the planner does not wait for every value (`modules.py:1239-1248`). The resulting map-over is the same as for a non-loop step; only the waiting differs.

### Output shapes

The rule is **map-over structure : iterations : the output's own type**. With `last_iteration` the iterations level is absent.

| Case | `last_iteration` | `all_iterations` | Evidence |
|---|---|---|---|
| unmapped, dataset output | dataset | `list` with identifiers `"0"`, `"1"`, ... | `loop_all_iterations.gxwf-tests.yml:5-12` |
| unmapped, `list` output (loop-carried list) | `list` {a, b} | `list:list` - round outer, {a, b} inner | `loop_collections.gxwf-tests.yml:20-41` |
| mapped over `list`, dataset output | `list` {a, b, c} | `list:list` - sample outer, round inner | `loop_mapped.gxwf-tests.yml:12-39` |
| mapped over `list`, `list` output | `list:list` | `list:list:list` (**Inferred**, untested) | `test_workflow_loop_mapped.py:1026`; `loop.py:360`, `loop.py:376-378` |
| subcollection-mapped `list:list` -> `list` | `list:list` {a:{x,y}, b:{x}} | `list:list:list` (**Inferred**, untested) | `loop_mapped_identifiers.gxwf-tests.yml:61-76` |

Further verified facts:

- **Ragged round counts** are allowed and tested. In `loop_mapped.gxwf-tests.yml:20-39` sample a ran 2 rounds, b ran 1 and c ran none, giving inner lists of 2, 1 and 0 elements.
- **A sample that runs zero rounds** is a null dataset under `last_iteration` (`loop_mapped.gxwf-tests.yml:19`) and an empty inner list under `all_iterations` (`:36-39`).
- **Element identifiers** on the map-over axis come from the mapped collection's structure (`loop.py:376-383`). On the iteration axis they are the round numbers as strings (`loop.py:364`).
- **`all_iterations` elements are the rounds' own datasets, not copies** (`loop.py:320-322`). `last_iteration` dataset outputs are stand-in HDAs created up front and later filled with `copy_from` the last round's dataset (`loop_run.py:834-847`, `:885-915`).
- **A parameter-valued output under `all_iterations` is refused**, at validation where the kind is known statically (`loop.py:195-201`) and otherwise at run time (`test_workflow_loop_mapped.py:283-307`).

### The same list, looped two ways

Whether a list is looped per element or as a whole is decided only by the subworkflow input's declared type. This choice changes three things at once.

| | Body input declared `data` / `int` | Body input declared `collection` (`list`) |
|---|---|---|
| What loops | each element on its own | the list as a whole |
| `when` sees | the element (`inputs.i1 < 5`) | an array (`inputs.numbers[0] < 4`) |
| Round count | per element, ragged | one count for all elements |
| `all_iterations` shape | `list:list` = element : round | `list:list` = round : element |
| Evidence | `loop_mapped.gxwf-tests.yml:20-39` | `loop_collections.gxwf-tests.yml:27-41` |

This follows from Galaxy's map-over rule, so it is consistent. It is still a fork users will hit, and the two results have the same collection type with the axes swapped.

### Comparison with non-loop steps on dev

| | Mapped subworkflow (dev) | Mapped conditional step (dev) | Mapped loop (PR) |
|---|---|---|---|
| Map-over decision | `plan_map_over` | `plan_map_over` | `plan_map_over` (same) |
| `when` | per slice, values passed down (`modules.py:1268-1309`) | per slice | per sample before every round (`loop_run.py:364-398`) |
| Body execution | once, on whole collections; inner steps map | n/a | once per sample per round, on scalars |
| Inner step outputs | implicit collections | implicit collection | hidden single datasets (`run.py:892-894`) |
| Step outputs | the inner implicit collections | implicit collection, null elements where skipped | new collections built by loop code (`loop.py:371-396`) |
| Skipped element | null dataset element | null dataset element | null element (`last_iteration`) or empty list (`all_iterations`) |
| Failure in one element | downstream jobs of that element pause | same | same, but only for `last_iteration` dataset outputs - see below |

Because the body runs per sample, **every body step is replicated per sample, including steps the mapped input never reaches**. This is tested: in `loop_mapped_identifiers.gxwf.yml:78-81` the step `shared_name` reads only the shared input, and its output is still per sample and round (`loop_mapped_identifiers.gxwf-tests.yml:46-60`). Loops therefore have "callable boundary" semantics by construction. Whether dev's non-loop mapped subworkflows behave the same is the subject of #23676; that comparison is left to the Q2 write-up and was not re-verified here.

### Inconsistencies and design questions

1. **The editor does not model the `all_iterations` list level.** (Verified.)
   - `SubWorkflowModule.get_all_outputs` is unchanged (`modules.py:1161-1209`), and the client only has the option label (`client/src/components/Workflow/Editor/Forms/FormLoop.vue:73`). The loop step's output terminals keep the subworkflow's native types.
   - At run time the output is a `list` or `list:T`. The framework test relies on it: a tool step after the loop maps over the rounds (`loop_all_iterations.gxwf.yml:45-50`, expected in `loop_all_iterations.gxwf-tests.yml:13-20`).
   - Consequences in the editor: a dataset output connected to a data input shows no map-over where the runtime maps; connecting it to a collection input is rejected (`client/src/components/Workflow/Editor/modules/terminals.ts:735`), so "reduce over all iterations" cannot be wired in the editor.
   - This is the same class of problem as the subworkflow-mapping work: the editor and the runtime disagree about collection depth.
2. **A loop-carried collection must keep its type, identifiers and order.** (Verified.)
   - `check_feedback` fails the loop otherwise (`loop.py:505-537`). Tested for order (`test_workflow_loop.py:612-619`) and for identifiers in the unit tests (`:455-486`).
   - The check runs at run time, per round, not when the workflow is saved.
   - The code and commit message give no rationale. CWL lets arrays change length between iterations. The rule excludes "drop converged samples", "accumulate a list" and "loop until the list is empty".
   - `last_iteration` collection outputs already wait for the loop to end (`loop_run.py:849-871`), so pre-created output shape does not obviously require the rule.
3. **Failure isolation depends on the output method.** (Verified by code; untested.)
   - With `last_iteration` dataset outputs, a failed sample's output goes to error and the others continue (`loop_run.py:442-453`, `:889-892`; tested in `test_workflow_loop_mapped.py:339-353`).
   - With `all_iterations`, any failed sample fails the whole step and no list is built (`loop_run.py:682-684`). The same holds for `last_iteration` collection-valued outputs (`loop_run.py:859-864`).
   - No test in `test_workflow_loop_mapped.py` uses `all_iterations`.
   - The PR description's "a sample that fails doesn't stop the others" is true for scheduling the other samples' rounds, not for their outputs in these two cases.
4. **Only dataset `last_iteration` outputs let downstream steps start early.** Collection outputs and all `all_iterations` outputs exist only once every sample has ended (`loop_run.py:668-670`, `:849-851`). The class docstring says so (`loop_run.py:728-735`). A slow sample therefore blocks downstream steps for the fast ones in those cases.
5. **Loop output collections are not implicit collections.** They are built with `model.DatasetCollection(...)` directly (`loop.py:390-396`) and added as plain HDCAs (`loop_run.py:700-704`, `:873-883`), with no implicit-collection job link. **Inferred:** the history panel will not show them as "mapped over" collections with a job-state summary. Not checked in the client.
6. **Collection semantics are not specified.** `lib/galaxy/model/dataset_collections/types/collection_semantics.yml` and `doc/source/dev/collection_semantics.md` are untouched. The PR adds no Galaxy user documentation for loops beyond the two config options.

### Unresolved questions (Q4)

- Should the editor type `all_iterations` outputs as `list` / `list:T` before this merges, or should `all_iterations` be deferred?
- Why must a fed-back collection keep its identifiers and order? Is a shape-changing carried collection a planned later step or a deliberate limit?
- Should one failed sample fail the whole step under `all_iterations`, or leave a hole as in `last_iteration`?
- Is `sample : round` the wanted axis order for mapped `all_iterations`, given the whole-list form gives `round : element`?
- Should loop outputs be created through the collection manager as implicit collections, so the history treats them like other mapped outputs?
- Add tests for `list:paired`, for mapped `all_iterations` with collection outputs, and for mapped `all_iterations` with a failing sample?
- Add loop examples to `collection_semantics.yml`?

## Q5. Conditionals within the looped workflow

**Verdict: consistent with existing skipped-output semantics at run time; one editor inconsistency; one undecided design point (the single `when`).**

### Inner steps with their own `when`

- **Skipped outputs are the usual null datasets.** A round is scheduled by the normal invoker, so an inner conditional step that is skipped produces the same `expression.json` null placeholder as anywhere else. Nullness is decided by the helper the PR lifted out of `PickValueModule` (`modules.py:924-930`), so there is one definition. (Verified.)
- **`all_iterations` keeps skipped rounds as null elements**, so the list has one element per round. Tested: `loop_all_iterations.gxwf-tests.yml:42-59`, documented in `loop.py:322-324`.
- **A skipped step's output as the `last_iteration` loop output is null.** Tested: `loop_all_iterations.gxwf-tests.yml:60` (`last_small`). The loop's copy of it is hidden (`loop_run.py:910`).
- **A skipped output feeding a loop-carried variable is passed on as null** (`loop.py:430-433`; unit `test_next_iteration_inputs_pass_skipped_output_on`). The options are:
  - `default` replaces a null or skipped value, for parameter inputs only (`loop.py:443-444`, `:294-298`). Tested, including a falsy default (`loop_all_iterations.gxwf.yml:51-104`).
  - `pickValue` over two branch outputs. Tested for parameters (`loop_all_iterations.gxwf.yml:105-125`) and for datasets (`loop_collections.gxwf.yml:92-128`).
  - With neither, the null goes into the next round. For a data input there is no `default`, so the body receives the null dataset as any step downstream of a skipped step would. (Inferred; `check_feedback` skips null values, `loop.py:518-519`, unit `test_skipped_feedback_is_not_checked`.)
- **A skipped output feeding the loop's `when`** arrives in the expression as JavaScript `null`. (Inferred from `to_cwl` at `modules.py:382-383`; untested directly.)
  - `$(inputs.go)` then returns null, and the invocation fails with `when_not_boolean` (`modules.py:574-581`). The `boolean` case avoids this with `default: false` (`loop_feedback.gxwf.yml:79-104`).
  - `$(inputs.i1 < 10)` on null is true in JavaScript, so the loop continues until `workflow_loop_max_iterations` (`loop_run.py:391-394`). This matches CWL but is a trap.
- **A skipped collection is never null.** A skipped mapped inner step still outputs a collection, so `default` and `pickValue` never see it as null (`loop.py:474-475`, `:493-502`). See Q6.

### The loop inside a conditional, and the single `when`

- **A loop inside a conditional subworkflow is skipped without evaluating its own `when`.** The enclosing step passes `when_values=[False]` down. The loop reads it as the sample's `when_value` (`loop_run.py:273-284`), records the outcome `skipped` (`loop_run.py:374-377`) and schedules the body once with everything skipped (`loop_run.py:430`). This matches nested non-loop steps (`modules.py:1272-1275`). **Inferred; no test puts a loop inside a conditional subworkflow**, mapped or not.
- **The loop step has one `when`, and it is the "while" condition.** It is required (`loop.py:182-183`) and evaluated before every round, including the first (`loop_run.py:374`).
- **"Run this loop only if X" is a conjunction.** Write `when: $(inputs.X && inputs.i < 10)`.
  - Inputs without a loop rule keep their first value (`loop.py:435`).
  - `when` may read an input the subworkflow does not have (`loop_feedback.gxwf.yml:105-113`), also with only a default (`loop_step_inputs.gxwf.yml:75-84`).
  - A per-sample gate works the same way on a mapped loop (`test_workflow_loop_mapped.py:527-584`).
  - The alternative is to wrap the loop in a conditional subworkflow (previous bullet).
- **"Gate false" and "zero rounds" are the same outcome**, `skipped`. Outputs are null under `last_iteration` and an empty list under `all_iterations` (`loop_feedback.gxwf-tests.yml:18-31`, `loop_all_iterations.gxwf-tests.yml:62-70`). The loop is a `while`, not a `do-while`.
- **In the editor a step is either conditional or a loop.** `FormConditional` is hidden once a loop is set (`client/src/components/Workflow/Editor/Forms/FormDefault.vue:57-59`). The loop form's "Run while" is free-text JavaScript, where the existing conditional UI is a boolean connection. Switching the loop off keeps the condition as a plain skip condition (`FormLoop.vue:232`).

### Inconsistency: the editor treats loop outputs as always present

- `outputsAreConditional` returns false for a loop step (`client/src/stores/workflowStepStore.ts:141-147`). Its comment argues the loop is only skipped if `when` is false before the first iteration.
- The editor therefore accepts a loop output on a required data input, while rejecting the same connection from a conditional step (`client/src/components/Workflow/Editor/modules/terminals.test.ts:563-572`).
- At run time a zero-round loop yields null (`loop_feedback.gxwf-tests.yml:25-30`), which is exactly the case conditional steps are protected against.
- For conditional steps the editor's rule is what pushes authors to add a pick-value step. For loops the same null arrives unannounced.

### Unresolved questions (Q5)

- Should loop outputs be optional in the editor, since zero rounds gives null?
- Or should a zero-round loop pass its inputs through to its outputs instead of null, which would justify the editor's current view?
- Is one `when` enough, or is a separate gate wanted so the "while" condition stays a pure loop test?
- Should the editor offer the boolean-connection style for the loop condition as well as free-text JavaScript?
- Should a null reaching a comparison in `when` fail early instead of looping to the round limit?
- Add a test for a loop inside a conditional subworkflow, non-mapped and mapped?

## Q6. The pick value module

**Verdict: undecided design question. The PR adds a third pick-value mechanism that shares the null test with the existing module but duplicates the pick logic and diverges in four ways.**

### The three mechanisms after this PR

| | `pick_value` tool | `pick_value` module (on dev) | Loop `pickValue` (new) |
|---|---|---|---|
| Where | `lib/galaxy/tools/bundled/expression_tools/pick_value.xml` | `PickValueModule`, `modules.py:2482`, `:2580-2614` | `LoopInput.pick_value`, `loop.py:78-101`, `:471-490` |
| Declared | a tool step | a step of `type: pick_value` | a field of a loop rule inside the `loop` JSON |
| Modes | `first`, `first_or_default`, `first_or_error`, `only` | `first_non_null`, `first_or_skip`, `the_only_non_null`, `all_non_null` | `first_non_null`, `the_only_non_null` |
| All inputs null | by mode | fail, or a skipped output with `first_or_skip` | always fails, even with a `default` (unit `test_first_non_null_with_every_output_null_fails_even_with_a_default`) |
| Collections | n/a | mapped over: picks per element (`modules.py:2667-2704`) | whole collection, never null (`loop.py:474-475`) |
| Failure reason | job error | `expression_evaluation_failed`, no details | `loop_failed`, with details |
| Post-job actions | yes | yes (`modules.py:2791-2802`) | no |
| Waiting | job inputs | `_ensure_inputs_ready` (`modules.py:2644-2665`) | lazy, stops at first non-null (`loop.py:477-482`, `:493-502`) |

### (i) Loop `pickValue`

- **Implementation.** `outputSource` may be a list of two or more body outputs. `_pick_value` walks them in order and returns the first non-null value, or the only one (`loop.py:471-490`). It runs before `default` and `valueFrom`, in CWL's order (`loop.py:436-447`).
- **Reuse.** Only the null test is shared. The PR turned `PickValueModule._is_null_or_skipped` into the module-level `is_null_or_skipped` (`modules.py:924-930`) and calls it from both places. The pick itself is implemented a second time. (Verified.)
- **Unsupported and refused at save time.** `all_non_null`, `linkMerge: merge_flattened`, a list without `pickValue`, and a one-element list (`loop.py:254-275`; unit `test_list_output_source_refused`). gxformat2 lints the same rules (`gxformat2/lint.py:96-103`, `:361-372` on `origin/main`).
- **Vocabulary scope.** `pickValue` and `linkMerge` exist in gxformat2 only on `LoopInput` (`schema/v19_09/workflow.yml:712-771` on gxformat2 `origin/main`). Ordinary step inputs and workflow outputs have no such fields. Galaxy's `WorkflowStepInput.merge_type` column (`lib/galaxy/model/__init__.py:10246`) is not used; the rule lives in the `loop` JSON.
- **Already upstream.** gxformat2 `main` already contains the loop syntax, merged as gxformat2#305 (`c03999b`). Changing the syntax means changing gxformat2 again.
- **Tested.** Parameters: `loop_all_iterations.gxwf.yml:105-125`. Datasets: `loop_collections.gxwf.yml:92-128`. Waiting behavior: `test_workflow_loop.py:315-408`. Rules: unit tests `:521-640`.

### (ii) Existing pick-value steps in or after a loop

| Use | Works? | Evidence | Tested |
|---|---|---|---|
| `pick_value` tool after a loop, on a loop output | yes | `loop_feedback.gxwf.yml:114-126`; expects the loop value, or the default 42 when the loop ran zero rounds (`loop_feedback.gxwf-tests.yml:17`, `:31`) | yes |
| `pick_value` module in the body | **Inferred** yes: a round runs through the normal invoker, and a body's scalars never trigger the module's mapped path | used incidentally in `test_workflow_loop_mapped.py:716-721`, with no assertion on the picked value | not really |
| `pick_value` module output as a body output | known to validation: `_is_parameter_output` follows a pick step to its sources (`loop.py:246-250`) | unit `test_loop_all_iterations_of_parameter_output_refused` (`:247-262`) | validation only |
| `pick_value` module output fed back as a loop-carried value | **Inferred** yes; the module returns the picked HDA itself, which is a normal body output | - | no |
| `pick_value` module after a loop | **Inferred** yes: the module waits for pending inputs (`modules.py:2659`, `run.py:758-771`), which covers the loop's stand-in output until it is filled | - | no |
| `pick_value` tool in the body | **Inferred** yes; an ordinary tool step | - | no |

### Is this a second, divergent way?

Yes, in four concrete ways.

1. **Per-element versus whole-collection picking.** The module, when mapped over collections, picks element by element (`modules.py:2667-2704`). The loop's `pickValue` treats a collection as one non-null value. If the body's two branches are mapped conditional steps, the loop picks the whole first collection even when all of its elements are null. The code says so (`loop.py:474-475`). This only arises when the body maps internally, i.e. a loop-carried collection.
2. **No skip-tolerant mode.** The module's `first_or_skip` has no loop equivalent. `default` only works for parameter inputs, so for data inputs "every branch skipped" always fails the loop.
3. **Different failure reporting** for the same condition (`expression_evaluation_failed` versus `loop_failed`).
4. **No post-job actions** on a loop pick.

Can one be expressed through the other? Yes. `outputSource: [a, b], pickValue: first_non_null` equals a `pick_value` step in the body over `a` and `b`, exposed as a body output and named as the single `outputSource`. The loop form is sugar whose only added value is CWL v1.3 syntax compatibility.

Options, for the decision:

- **A. Keep the syntax, share the implementation.** Extract one pick function used by `PickValueModule._pick_from_replacements` and `loop._pick_value`, so modes, messages and null rules cannot drift. Smallest change. Leaves the collection divergence unless per-element picking is added.
- **B. Drop `pickValue` and `linkMerge` from the loop rule for now.** Loop inputs take one `outputSource`; authors use the `pick_value` module in the body. Less new surface while the feature is beta, and the existing module's modes, post-job actions and per-element behavior apply. Costs CWL v1.3 parity and needs a gxformat2 change, since #305 is merged.
- **C. Keep both as they are** and document the differences.

### Unresolved questions (Q6)

- Is CWL v1.3 parity for `pickValue` on loop inputs a goal, or is the `pick_value` module in the body enough for the beta?
- If kept: share one pick implementation with `PickValueModule`?
- If kept: should a collection of all-null elements count as null, or should picking be per element as in the module?
- Is a skip-tolerant pick (`first_or_skip`) needed for data inputs, given `default` is parameters-only?
- Add tests for the `pick_value` module in a loop body feeding a carried value, and for the module after a loop?
- Should the two paths report the same failure reason?
