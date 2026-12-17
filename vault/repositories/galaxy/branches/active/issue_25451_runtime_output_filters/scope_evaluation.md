Run via Opus 5.5 at default effort.

# Scope evaluation

**Recommendation: modest expansion.** Keep everything as implemented, and add three things in the code it already touches. (1) Carry the KEEP/RUNTIME decision through `ImplicitOutputPlan` into the outputs preview, so the tool form says a mapped output may hold nulls instead of reporting the first job's format. This is review 1's finding 4 and a known gap in the debrief. (2) Send the step's `input_connections` in the editor's `build_module` requests, and refresh outputs when a dataset input is connected or disconnected. Then an unconnected optional dataset counts as absent while editing, as it does after reload. Today the editor can offer an output, let the user connect to it, then drop it after save and reload. (3) Count a step default as unknown only for dataset inputs (test challenge finding 1), so an unconnected `default: false` parameter no longer offers an output every job drops. Leave out raising filter errors (#7465), null outputs for unmapped steps, and editor typing for lists with null elements (`list<dataset?>`, the incubator record). Add-ons A and B stay separate child branches. (2) is also the piece add-on A needs to decide `ext` filters while editing.

## Possible Decompositions

The branch's own diff (`2920c747ec5..HEAD`) is 706 insertions and 28 deletions over 7 files. About 300 lines are production code and the rest are tests. It sits on #25260 (five commits, not ours), so every option assumes #25260 lands first. The issue says mapping goes before the editor, so mapped outputs the editor newly offers always exist. Every option keeps that order.

**Option 1: one PR.** Baseline tests commit first, then the change. This is the branch as it stands.

**Option 2: baseline tests, then the change.**
1. `96436641b92` Baseline tests (151 lines in `test_tools.py` and `test_workflows.py`). They pin today's behavior: the editor hides outputs filtered on connected values, and map-over results depend on list order. They pass on `dev`+#25260.
2. Everything else.

**Option 3: by layer.**
1. Baseline tests.
2. `decide_output` / `OutputFilterDecision` with `filter_output` kept as a wrapper, plus `test_output_filter_decisions.py`. No caller passes unknown inputs yet, so behavior doesn't change.
3. Tool-run mapping. `ExecutionTracker.unknown_inputs` covers the mapped-over inputs, `plan_implicit_outputs` skips only DROP, and `_replace_data_inputs_with_job_datasets` gets `skip`. Adds the `test_tools.py` order tests. This fixes the `output_filter_by_element` `[tabular, txt]` case on its own.
4. Workflow steps and the editor together: `step_inputs_given_at_runtime`, `output_filter_state`, `WorkflowStepExecutionTracker.unknown_inputs`, the stored-state read in `ToolModule.execute`, `get_all_outputs`, and the `from_dict`/`from_workflow_step` connections. Also the #25201 test rewrites and the `build_module` test. These can't split further without breaking editor/invocation agreement.

**Option 4: Option 3 with piece 4 split.** 4a is the workflow-step side of mapping (step unknown inputs passed to `execute`), with the #25201 rewrites. 4b is the editor's `get_all_outputs`. 4a alone makes workflow steps create collections for outputs the editor still hides. That's harmless, and it follows the issue's order, but 4a can't be justified without 4b.

## As implemented

`decide_output` evaluates filters against a state where reading an unknown input raises, and returns KEEP, DROP or RUNTIME. Mapping skips only DROP outputs and fills the elements jobs drop with #25260's nulls. A workflow step counts its connected, step-default and runtime-set inputs as unknown, both in the editor's `get_all_outputs` and at invocation. The client and unmapped steps are unchanged.

| Pros | Cons |
|---|---|
| - Covers both checklist items in the issue, using the one shared check it proposes.<br>- The issue's example workflow completes in both list orders.<br>- Handles nested parameters, short-circuits and conditionals with unknown selectors, as the issue's details ask.<br>- Editor and invocation share a single definition of "unknown". | - The outputs preview still reports the first job's format for a RUNTIME output, and gives no hint of nulls.<br>- In live edits, `build_module` counts every dataset input as unknown. Reload counts unconnected ones as absent. An output filtered on `opt is not None` is offered while editing and gone after reload, which leaves a dangling connection.<br>- An unconnected parameter with a step default counts as unknown, so it over-offers.<br>- Accepted trade-offs from the issue remain: #25201's early `output_not_found` becomes nulls, collections of empty lists (ImageMagick), and unmapped steps can fail on newly offered outputs. |

## Modest expansion (recommended)

As implemented, plus: the decision exposed in the outputs preview (a schema field on `ToolOutputPreview`, shown in `ToolFormOutputs`), connections in `build_module` with an output refresh when connections change, and the step-default rule limited to dataset inputs.

| Pros | Cons |
|---|---|
| - Each piece fixes a gap this branch opens or leaves in code it touches. The preview and step-default gaps were named by the reviewers.<br>- The editor gives the same answer live as after reload, matching the issue's note that "the check needs the step's connections".<br>- The preview stops misdescribing runs whose collection will hold nulls. This is the order-dependence the issue is about, as the tool form shows it.<br>- Add-on A needs the connected upstream output in `build_module` to decide `ext` filters in the live editor, and this provides it. | - Touches the client: `Index.vue` request data, a refresh on connection change, and a preview display. The branch was backend-only.<br>- The preview gets a new schema field, so the client API types need regenerating.<br>- Refreshing on connection change adds `build_module` calls. They are debounced through the existing queue, but they still mean more requests. |

<details><summary>Details</summary>

- **Preview:** `plan_implicit_outputs` already holds the decision and discards it when building `ImplicitOutputPlan`. A boolean such as `may_be_null` on the plan and on `ToolOutputPreview` is enough. `planned_implicit_outputs` should also avoid copying the first job's format when that job drops the output.
- **Connections:** `services.js:getModule` posts `request_data` without `input_connections`. `ToolModule.from_dict` already reads them when present (added on this branch), so the server side is done. The client sends the step's current connections and re-requests when a dataset input's connection changes. Without the refresh, connecting after a form edit leaves stale outputs. If the refresh turns out costly, sending connections on form edits alone still fixes the common case, a step added and then configured.
- **Step default:** in `step_inputs_given_at_runtime`, add `default_value_set` names only for data and data_collection inputs. The editor state already holds a parameter's step default.
- **Legacy `RuntimeValue` dataset inputs** (test challenge finding 2): unconnected dataset inputs left to runtime are treated as absent. Before shipping, check whether invocation still accepts them. If it does, count them as unknown.

</details>

## Contracted: mapping only

Land `decide_output` and the mapping change for tool runs and workflow steps. The editor's `get_all_outputs` stays unchanged for now.

| Pros | Cons |
|---|---|
| - Smaller, and it is the first step in the issue's own order.<br>- Removes list-order dependence for tool runs. | - The workflow half counts connected values as unknown only so it agrees with the editor. Without the editor change, steps create collections for outputs the editor hides.<br>- The issue's headline case, "you can't build it in the editor", stays broken.<br>- Better as a decomposition (Option 3/4) than as the final scope. |

## Contracted: tool-run mapping only

Treat only mapped-over inputs as unknown, and leave workflow steps as #25201 left them.

| Pros | Cons |
|---|---|
| - Keeps #25201's early `output_not_found` for workflows.<br>- Smallest change that fixes the `output_filter_by_element` tool-run table. | - Workflows still depend on list order, since #25201 makes the first element decide. That is half the issue.<br>- Leaves editor and invocation disagreeing, the problem the issue's single check exists to solve. |

## Larger expansion: unmapped steps give null instead of failing

When an unmapped workflow step's RUNTIME output is dropped, create a skipped/null output, as `when` does, instead of failing consumers with `output_not_found`.

| Pros | Cons |
|---|---|
| - Matches the issue's framing that the step "has the output, but it may be null, like a step skipped by `when`" for mapped and unmapped steps alike.<br>- Removes the new failure mode that comes from offering more outputs on unmapped steps. | - Changes #24155 (optional inputs connected to a dropped output count as unconnected), and depends on how #24838/#25261 settle running on nulls.<br>- The issue explicitly accepts the unmapped failure, and #7466 history makes this contentious.<br>- Add-on B (asserted outputs) gives authors a way to opt into failing, which covers much of the motivation. |

## Larger expansion: editor types for lists with null elements

Mark RUNTIME mapped outputs as `list<dataset?>` in the editor, so connections can reason about null elements.

| Pros | Cons |
|---|---|
| - The issue's last open loop: the editor offers these outputs but can't say they may hold nulls. | - It is its own record (`issues_incubator/editor_lists_of_optional_datasets`) and touches collection types in the client and Python, `collection_semantics.yml` and subworkflows. That is far bigger than this branch.<br>- The issue rejects marking these outputs optional, because that would block Filter null. |

## Larger expansion: raise filter errors (#7465)

Stop treating a failing filter as "keep".

| Pros | Cons |
|---|---|
| - The issue notes it becomes easier after this branch, since reading an unknown value no longer looks like a tool bug. | - It would surface bugs in many existing tools, and is unrelated to the order-dependence fix.<br>- The issue lists it as a rejected alternative. |

## Alternative: create the collection if any job keeps the output

For tool runs, evaluate every job and skip the collection only if all of them drop it.

| Pros | Cons |
|---|---|
| - Avoids collections of empty lists (ImageMagick) and matches #21251's expectation. | - The preview expands only the first job, so it would be wrong.<br>- Workflows would need different rules from tool runs.<br>- The issue rejects it. |

## Add-ons (separate child branches)

- **A, `issue_25451_declared_ext_filters`:** decides `ext` filters from an upstream output's fixed declared format. It narrows the over-offering in the base (dada2 `removeBimeraDenovo`), and it restores #25201's early failure where the format is fixed (`fastq_to_fasta`). In the live editor it depends on connections reaching `build_module`, which is expansion (2) above.
- **B, `issue_25451_asserted_outputs`:** lets authors assert that an output is present, so a drop fails instead of becoming null. It answers the #24838 concern and partly the unmapped-step expansion. With expansion (1), the preview and editor could show an asserted output as never null.
- Neither changes the base's scope. Both build on `decide_output` and the step's unknown inputs, so the base's shape suits them.
