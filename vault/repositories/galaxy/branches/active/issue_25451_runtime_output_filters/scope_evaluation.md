Run via Opus 5.5 at default effort.

# Scope evaluation (second, after the re-scope)

**Recommendation: modest expansion, of one item.** Keep everything as implemented. When a mapped workflow step plans its outputs, also count a parameter as unknown if the run form or the API's `parameters` sets it to a value other than the one the editor saw. Today `ToolModule._step_unknown_inputs` takes the unknown inputs from the stored state, but `plan_implicit_outputs` decides from the runtime state, and that includes those overrides. So an output the editor offers can end up with no collection, and a connected step fails with `output_not_found`. That is the failure this branch exists to remove for mapped steps, and the issue's own rule counts anything "set at runtime" as unknown. The re-scope widened the gap: a parameter with a step default was RUNTIME before the re-scope, and is now read as known. The fix is small and sits in code the branch wrote. If it gets a comparison wrong, the output becomes RUNTIME, which is the safe direction. Nothing else should join the branch. Add-ons A and B stay separate child branches. Marking may-be-null outputs in the editor, typing them `list<dataset?>`, raising filter errors, and nulls for unmapped steps stay follow-ups or rejected. The three-PR stack that the whole-re-scope review suggested is a decomposition choice, not a scope change: every piece stays on this branch. The fix to #25260's placeholders (`69aae21fd6a`) also stays here; offer it on the #25260 review, but don't move it off the branch.

## Possible Decompositions

The branch's own diff (`2920c747ec5..cb06441fb44`, 35 commits) is 2,450 insertions and 102 deletions over 35 files. About 930 changed lines are production code: roughly 600 server and 250 client lines, plus 8 lines of generated schema. The rest is tests and test tools. Every option assumes #25260 (with #25201) lands first. Every option also keeps the rule from the first evaluation: workflow-step mapping and the editor's `get_all_outputs` land together, so the editor and invocation agree on what's unknown. The commit history was rewritten for splitting ([baseline_refactor](baseline_refactor.md)): the baseline tests come first, then three pure refactors, then the feature commits.

**Option 1: one PR.** The branch as it stands: baseline tests, refactors, feature.

**Option 2: prelude, then the feature.**
1. **Prelude (about 220 lines, no behaviour change).** `96436641b92` baseline tests, `3d23e6e6b1d` output planning helpers, `ec846d69211` the Selenium undo step, `5ac5ae6fffc` `useStepModuleBuilds` extracted from `Index.vue`. Reviewable against #25260 alone.
2. Everything else.

**Option 3: the whole-re-scope review's three-PR stack, after the prelude.**
1. **Prelude**, as in Option 2.
2. **Core plus step defaults (server).**
   - `decide_output`/`decide_outputs` and the unknown-value state in `execution_helpers`.
   - `batched_input_names`.
   - Tool-run and workflow-step mapping with `step_unknown_inputs`.
   - `get_all_outputs`, and `from_dict`/`from_workflow_step` connections.
   - Parameter step defaults read as known.
   - The placeholder and unbuilt-structure fixes (`69aae21fd6a`, `65de54c5151`), and the performance commit `34b225a2a24`.
   - The matching unit and API tests.
3. **Outputs preview.** `elements_may_be_null` on `ImplicitOutputPlan` and `ToolOutputPreview`, the format rule in `_implicit_output_format`, regenerated `schema.ts`, `ToolFormOutput.vue`, and the preview API and vitest tests. It needs only 2's RUNTIME decision.
4. **Editor connections.**
   - The server side: `build_module` reading `input_connections`, `in` and `refresh_outputs`, and `outputs_depend_on_connections`.
   - The client: `useStepModuleBuilds` refreshes, `buildModule.ts`, and the step store and `Node.vue` keeping workflow outputs as invalid terminals.
   - The refactor and copy guard, and the E2E test.
   - It depends on 2. Pieces 3 and 4 don't depend on each other.

   One caveat: until 4 lands, live form edits don't send `in`. So 2's step-default rule holds only after a reload, but the form shows the default anyway, so the two rarely differ.

**Option 4: Option 3, with tool-run mapping split out first.**
- 2a: `decide_output`, `ExecutionTracker.unknown_inputs` over mapped-over and batched inputs, and `plan_implicit_outputs` skipping only DROP, with the `test_tools.py` order tests. This fixes the issue's `output_filter_by_element` `[tabular, txt]` table without touching workflows.
- 2b: workflow-step unknown inputs, `get_all_outputs`, and step defaults, together with #25201's test rewrites.
- 3 and 4 as in Option 3.

**Option 5: any of the above, with the #25260 fix offered upstream.** `69aae21fd6a` and its test commit `674382a573f` fix crashes in #25260's placeholder naming: a label or `structured_like` that reads guarded state. #25260 alone reaches them when a later element drops an output the first element kept. They can go to mvdbeek as a suggestion on #25260, or as a two-commit PR right after it. This branch keeps them until one of those happens.

## As implemented

Output filters are decided KEEP, DROP or RUNTIME against a state where reading an unknown input raises. Mapped steps create collections for KEEP and RUNTIME outputs and fill dropped elements with nulls. The editor hides only DROP outputs. The re-scope added three things:

- the outputs preview's `elements_may_be_null`;
- the editor sends a step's connections and refreshes its outputs when they change, so live editing and reload agree;
- parameter step defaults read as known values.

| Pros | Cons |
|---|---|
| - Covers both checklist items of the issue, through the one shared check it proposes, and every gap the first evaluation named.<br>- Hardened twice: test challenges, E2E polish, performance, Codex and thermo-nuclear reviews. The history is arranged for splitting.<br>- Unfiltered tools pay nothing (8 us per `get_all_outputs`).<br>- The add-ons build on `decide_outputs` and `_output_filter_state` cleanly. | - Run-form and API `parameters` overrides aren't counted as unknown. A mapped step's output that the editor offers can get no collection (see the recommended expansion).<br>- About 2,450 lines including tests, so review needs a split.<br>- False flags remain (dada2 `.ext`, constant connected parameters, outputs every element keeps). They make the editor noisier but never break a run.<br>- The trade-offs the issue accepts remain: #25201's early `output_not_found` becomes nulls, ImageMagick gets collections of empty lists, and unmapped steps can fail on newly offered outputs. |

## Modest expansion: count run-time parameter overrides as unknown (recommended)

As implemented, plus: when a mapped workflow step plans its outputs, a parameter whose `step_updates` value (from the run form or the API's `parameters`) differs from the value the editor reads counts as unknown. The editor reads the stored value, or the step default when there is one. Unmapped steps and the editor don't change.

| Pros | Cons |
|---|---|
| - It closes the remaining way an output the editor offers on a mapped step goes missing. That is the guarantee the issue orders mapping first for.<br>- It is the issue's own definition: "anything connected or set at runtime" is unknown.<br>- It is in code the branch wrote (`_step_unknown_inputs`). The re-scope opened part of it: parameter step defaults, which the run form shows and lets users change.<br>- `bioblend`/planemo `params` use this path, so it is not only the expanded run form.<br>- Small: tens of lines and one API test. A wrong comparison errs toward RUNTIME, the safe side. | - The problem predates the branch: dev's first-job decision has it too, and the whole-re-scope review rated it low.<br>- The expanded run form sends every unconnected parameter. So the values must be compared, not just the keys, and the comparison must use the decoded value the job gets (the trap of review finding 1).<br>- A second recommended change parks the branch for John's decision under the workhorse process. |

<details><summary>Details</summary>

- **Where it goes wrong today.** `ToolModule.execute` calls `compute_runtime_state(step_updates=progress.param_map.get(step.id), replace_default_values=True)`. `step_updates` are applied after step defaults, so they win. `_step_unknown_inputs` decodes `step.tool_inputs` (the stored state) and derives unknowns from it. `WorkflowStepExecutionTracker.plan_implicit_outputs` then evaluates `decide_outputs` on the runtime `example_params` with that unknown set. Suppose the editor saw `flag = true` and offered `out_1`, and the run form sends `flag = false`. Then the plan says DROP for every element, no collection is created, and a step connected to `out_1` fails with `output_not_found`.
- **Shape of the fix.** Pass the step's `step_updates` to `_step_unknown_inputs`. Add each prefixed name whose value after `check_param` differs from the value the editor reads. `same_form_value`, which the step-default code already uses, or a comparison of `params_to_strings` output, is enough. Counting every key in `step_updates` as unknown is simpler. But it would create all-null collections, visible in the history, for outputs the editor hid, on every expanded-form run.
- **Test.** One API test in `test_workflows.py`. A mapped `output_filter_with_input` step has a stored `produce_out_1: true` and `cat1` connected to `out_1`. It is invoked with `parameters` setting it false. Expect the invocation to schedule, with `out_1` a collection of nulls.
- **The add-ons.** A and B don't touch this path. B's assertions would still fail an element whose override drops an asserted output, which is right.

</details>

## Contracted: back to the original scope (the alt)

Drop the re-scope, and land `issue_25451_runtime_output_filters_alt_original_scope` (`09ae206e15e`).

| Pros | Cons |
|---|---|
| - About half the size, and backend-only.<br>- Already hardened once. | - It brings back the live-versus-reload disagreement: an output offered while editing disappears after save and reload, leaving a dangling connection.<br>- The preview misdescribes runs whose collections hold nulls.<br>- Unconnected parameters with step defaults over-offer again.<br>- The first evaluation's reasons for expanding still hold, and the re-scope work is done and reviewed. |

## Contracted: editor connections leave the branch

Move the client work, meaning `build_module` connections, refresh and invalid workflow-output terminals, to a follow-up branch, and keep core, step defaults and the preview here.

| Pros | Cons |
|---|---|
| - A backend-only PR with a smaller client review.<br>- The client is where most of the remaining risk sits: queueing races, and refresh after refactor, copy and duplicate. | - Without it, the editor's live answer differs from the one after reload, and the issue says "the check needs the step's connections".<br>- The pieces already split cleanly as stacked PRs (Option 3), which gives the same review benefit without leaving the branch. That makes this a decomposition, not a contraction. |

## Larger expansion: mark may-be-null outputs in the editor

`get_all_outputs` would return the decision, and the editor would badge RUNTIME output terminals "may be null", as the tool form preview now does.

| Pros | Cons |
|---|---|
| - Authors would see which outputs may hold nulls. Today only the run form's preview says so.<br>- It is the visible half of the incubator's `list<dataset?>` typing. | - The base's false flags, such as dada2 and outputs every element keeps, would all be badged. Without A or B the badge is noisy and gives the author no way to clear it.<br>- It belongs with the typing record (`issues_incubator/editor_lists_of_optional_datasets`) and B's "Require output" toggle, which gives the badge something to switch.<br>- More client surface on an already large branch. |

<details><summary>Details</summary>

`addons.md`'s dada2 table says the base editor offers all three outputs "as may-be-null". It offers them, but nothing in the editor marks them: `elements_may_be_null` reaches only `ToolFormOutput.vue`. The whole-re-scope review lists this as a follow-up. That table cell should read "all three, unmarked".

</details>

## Larger expansion: fold in add-on A or B

Put A's declared-`ext` decisions or B's asserted outputs on this branch.

| Pros | Cons |
|---|---|
| - B removes the main reason to worry about #24838: an author can turn a may-be-null output into a guaranteed one.<br>- A removes one IWC false flag. | - John asked for them as separate optional add-ons, and nothing here needs them.<br>- A needs further client work to stay consistent while editing, and adds an orphan-dataset failure mode. `addons.md` recommends holding it.<br>- B adds about 700 lines, including tests, and has an open gxformat2 key-name question.<br>- Both stack cleanly on the base. The thermo-nuclear review's per-step planning object (finding 7) belongs with whichever lands first. |

## Smaller gaps considered and left out

| Gap | Why left out |
|---|---|
| Conditional selectors with a step default stay unknown (Codex #3) | The conservative direction: an output every job drops is offered and filled with nulls, never the reverse. Deciding it would mean replacing the conditional's case in the filter state. |
| `outputs_depend_on_connections` is true for any filtered tool | It only costs extra refreshes. A tighter rule needs static analysis of filter text. |
| Duplicate selection and redo of a copy refresh steps that didn't need it | Bounded by the selection, and each refresh is cheap. |
| Undo of a form edit doesn't restore dropped workflow outputs | Predates the branch. |
| `batched_input_names` walks the request alongside `meta.py`'s classifier | The fix is to have `MappingParameters` carry the names, across the legacy, tool-request and async paths. That is a separate refactor. |
| Move `output_filter_state`/`step_parameter_defaults` out of `modules.py` | Circular import with #25260's `step_input_form_defaults` until #25260 lands. A follow-up. |
| Cache compiled filter code | Predates the branch (about 12 us per evaluation). A separate change. |

## Larger expansions the first evaluation rejected (still rejected)

| Scope | Why still out |
|---|---|
| Unmapped steps give null instead of failing | Changes #24155 semantics, depends on #24838/#25261, and the issue accepts the unmapped failure. Add-on B gives authors the opposite opt-in. |
| Raise filter errors (#7465) | Exposes bugs in many tools, and is unrelated to the order fix. The issue rejects it. |
| Create the collection if any job keeps the output | The preview expands only the first job, and workflows would need different rules. The issue rejects it. |
| Editor types `list<dataset?>` | Its own incubator record, and far larger than this branch. |
