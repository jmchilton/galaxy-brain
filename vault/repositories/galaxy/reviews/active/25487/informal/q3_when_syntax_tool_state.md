# Q3 — `when` syntax, step-scoped inputs and tool-state validation vs. the loop PR

Informal design review of [galaxy#25487](https://github.com/galaxyproject/galaxy/pull/25487) (loops), with [galaxy#25002](https://github.com/galaxyproject/galaxy/pull/25002) (rename from step inputs) and [gxformat2#306](https://github.com/galaxyproject/gxformat2/pull/306) (`valueFrom`, `scope: step`, `step_inputs`).

Read-only research, 2026-12-21. Nothing was run. Refs:

- `LOOP` = `~/projects/worktrees/galaxy/pr/25487` @ `5dd764559155` (merge-base `0ef487ad97c7`)
- `P25002` = `~/projects/worktrees/galaxy/pr/25002`, PR head `52b9875fc31d` (fetched; the checkout is still the review branch `296e2764b8c`, and the review record is on `8dd9549cab94`)
- `GXF` = `~/projects/repositories/gxformat2` `origin/main` @ `c03999b`; #306 head `eb12e4e`
- `GTU` = `~/projects/repositories/galaxy-tool-util-ts` `origin/main` @ `bcb823f`

## Verdict

- **Loops themselves are neutral for tool state.** A loop is only allowed on a subworkflow step, lives in its own `workflow_step.loop` JSON column, and its carried variables must be real subworkflow inputs. Nothing loop-specific lands in `state`/`tool_state`.
- **The PR is not a step toward cleaner `when`, and it widens the pattern John wants to retire.** It adds more places that read the one merged `inputs` namespace (loop `when`, loop-rule `valueFrom`, step-input `valueFrom`), more non-tool inputs that are identified only by name (typed loop gates, default-only gates, computed gates), and two more copies of the `inputs.X` regex.
- **Galaxy in the loop PR does not read `scope` and has no `step_inputs`.** It pins the gxformat2 that defines both. A workflow written the way #306 recommends converts, saves with the mark dropped, and (by inference) fails when the expression is evaluated.
- **Sequencing:** loops do not need to wait for #25002. Both need the `scope: step` decision in #306, and Galaxy should honour it in the `valueFrom` commit (which the author offers to split out) before either lands. That is small now and a three-site legacy problem later.

## (a) How artificial `when` inputs are represented today

### Verified

| Layer | Representation | Evidence |
|---|---|---|
| Editor | "Conditionally skip" writes `when: "$(inputs.when)"` and an empty `input_connections.when`. The port is synthesized client-side for any connection name that is not a tool input and that the expression references. Its type is hard-coded `boolean`. | `LOOP` `client/src/components/Workflow/Editor/Forms/FormConditional.vue:23-26`; `client/src/stores/workflowStepStore.ts:497-520`, `:548-557` |
| Native `.ga` | `"when": "$(inputs.when)"` on the step, plus `input_connections.when`. No `inputs[]` entry, no `in` entry, nothing in `tool_state`. | IWC clone: 184 steps with `"when": "$(inputs.when)"` across 129 files; a sampled file has `when` in `input_connections` and absent from `tool_state` |
| Format 2 | `in: {when: some_step/out}` next to the real tool inputs, and `when: $(inputs.when)`. gxformat2 `main` has no special handling; it is just another `in` entry. | `GXF` `gxformat2/normalized/_conversion.py:1448-1451` (all `in` entries become connections) |
| DB | A `WorkflowStepInput` row with `name="when"` and a `WorkflowStepConnection` to it. No column tells it apart from a tool input. The expression is `WorkflowStep.when_expression`. | `LOOP` `lib/galaxy/model/__init__.py:10231-10252`, `:9888` |
| Save | Any connection name is accepted; nothing checks it against the tool. | `LOOP` `lib/galaxy/managers/workflows.py:2747-2781` |
| Runtime, tool step | Every step input that is not in the execution state goes into `extra_step_state`, and the expression sees `{**extra_step_state, **execution_state.inputs}` as one `inputs` object. | `LOOP` `lib/galaxy/workflow/modules.py:3749-3774` |
| Runtime, result | The boolean result is written **into the tool state**: `execution_state.inputs["__when_value__"] = when_value`. It is then popped or ignored in four places. | `LOOP` `modules.py:3780-3782`; popped at `modules.py:2926` (before `JobInternalToolState` validation), `lib/galaxy/tools/execute.py:435` and `:859`; ignored by the job cache at `lib/galaxy/managers/jobs.py:494` |
| Runtime, subworkflow step | Same loop with `execution_state={}`; `inputs` is only connections and defaults. | `LOOP` `modules.py:1279-1297` |

So the stored workflow does not carry `when` in `tool_state`. The injection John describes happens in three places:

1. **In the connection namespace.** The gate shares `in` / `input_connections` / `workflow_step_input` with tool parameters, unmarked.
2. **In validators, which rebuild it.** gxwf injects connections into state as `ConnectedValue` markers and then has to exempt the leftovers by regex over the expression. The connection validator invents a fake parameter: `inputs.when = { name: "when", statePath: "when", type: "boolean" }`. (`GTU` `packages/cli/src/commands/validate-workflow.ts:425-441`, duplicated in `validate-workflow-json-schema.ts:489-505`; `packages/connection-validation/src/graph-builder.ts:164-165`, `:199-200`)
3. **At runtime**, as `__when_value__` in the per-job state.

### Why it hurts validation

- **"Unknown connection key" stops being a clean rule.** It becomes "unknown, unless a regex finds the name in an expression". John's two comments on #25002 state this, and state the preference to keep the rule ([first](https://github.com/galaxyproject/galaxy/pull/25002#issuecomment-7139830424), [second](https://github.com/galaxyproject/galaxy/pull/25002#issuecomment-7139925919)).
- **The regex is copied, and the copies differ.** Client tokenizer `whenExpression.ts`; gxwf `stepLevelConnectionKeys` twice; #25002 adds `STEP_INPUT_REFERENCE_PATTERN` in Python and `renameStepInputReferences` in the client; the loop PR adds `INPUT_REFERENCE` (`LOOP` `lib/galaxy/workflow/loop.py:64`) and `unconnectedReference` (`LOOP` `client/src/components/Workflow/Editor/modules/loop.ts:151`); #306 adds `_expression_references` in gxformat2 lint.
- **Dynamic access defeats it.** `inputs[name]` cannot be resolved statically, so the editor and the loop runtime both fall back to "everything" (`workflowStepStore.ts:528-530`; `loop.py:408-418`).
- **Gate inputs have no type.** The editor guesses `boolean`; gxwf has nothing for names other than `when`, which is the cause of the 252-of-362 skipped edges in vault finding `repositories/foundry/findings/2026-10-29/22-gxwf-connections-gate-input-cascade.md`.
- **Name collisions are silent.** If a tool later gains a parameter with the gate's name, the connection goes to the tool. mvdbeek raises this in the [option 3 comment](https://github.com/galaxyproject/gxformat2/pull/306#issuecomment-7614220089).
- **No model matches what `when` sees.** `projects/foundries/WHEN_SCHEMA_VIA_COMPILE.md` §4 in the vault: `inputs` is `to_cwl` over legacy nested state merged with extras, which no existing `StateRepresentationT` describes.

## (b) What each PR does, and how they relate

### galaxy#25002 (open, not draft)

- Lets a `RenameDatasetAction` read `$(inputs.name)`, where `name` is a tool input, a connected extra input, or an extra input with only a default (`P25002` head, `lib/galaxy/workflow/modules.py` `_referenced_step_input_values`).
- The editor auto-adds a port for the referenced name.
- Fixtures connect bare, unmarked extras (`sample_name`, `lane`, `suffix`). It reads no `scope`.
- It **extends** the pattern from `when` to a second expression site. John's question there is unanswered on that PR; dannon's review asks for it to be settled first.

### gxformat2#306 (open, not draft)

- `valueFrom` on step inputs, round-tripped through the native `in` block as `value_from`.
- A typed native `in` entry, `NativeStepInputSetting`, with `default`, `value_from` and `scope`. This is the first typed structure for step-level input settings in the native schema, and it is the right hook.
- `scope: step` on an `in` entry, read as `step_inputs.<name>`. This is "option 3", and it answers John's [comment on #306](https://github.com/galaxyproject/gxformat2/pull/306#issuecomment-7594674526) directly.
- Lint: `step_inputs.x` needs a marked input; `inputs.x` in a `valueFrom` or `rename` must not name a marked one; on an inline subworkflow step, an `in` name must be a subworkflow input or marked.
- Legacy: an unmarked name is accepted "if it is anywhere in the `when`". The check is a substring test (`any(name in when.text ...)` in the diff of `gxformat2/lint.py`), which is looser than gxwf's regex.
- The description says plainly: "Galaxy doesn't read `scope` yet."
- mvdbeek's [last comment](https://github.com/galaxyproject/gxformat2/pull/306#issuecomment-7865053781) says the `scope: step` question is the one thing still needed from John.

### galaxy#25487 (draft)

Verified against `LOOP`:

- **No `scope`, no `step_inputs`.** No match for either in `lib/galaxy/workflow`, `lib/galaxy/managers/workflows.py`, `lib/galaxy/tools/expressions`, `lib/galaxy_ext/expressions` or the editor client.
  - Import reads only `default` and `value_from` from an `in` entry (`lib/galaxy/managers/workflows.py:2526-2542`).
  - Export writes only those two (`lib/galaxy/model/__init__.py:9987-9997`), so a Galaxy round trip drops `scope`.
  - The migration adds `workflow_step.loop` and the rounds table; `workflow_step_input` gets no column (`lib/galaxy/model/migrations/alembic/versions_gxy/4f0d1c9be7a3_add_workflow_loop_rounds.py:59-89`).
  - The client's `StepInputDefaults` type is `{ default?, value_from? }` (`client/src/stores/workflowStepStore.ts:102-103`).
- **It pins the gxformat2 that has both** (`pyproject.toml`, `gxformat2 @ eb12e4e`).
- **Loop state is structured and separate.** `loop` is a pydantic model with `extra="forbid"`, stored as JSON (`lib/galaxy/workflow/loop.py:78-104`; `model/__init__.py:9889`). A loop on a non-subworkflow step is refused (`loop.py:165-166`). A loop rule must name a subworkflow input (`loop.py:205-209`).
- **`valueFrom` results for real tool parameters are written into the execution state before validation** (`modules.py:3775-3777`), so they are valid tool-state values. Results for other names are not written there.
- **Where it widens the unmarked-extra pattern:**
  - Loop gates are typed `boolean | integer | float | text`, still guessed from the expression (`workflowStepStore.ts:546-557`).
  - A gate may have only a default: fixture `condition_default` has `limit: {default: 7}` and `when: $(inputs.i1 < inputs.limit)`, where `limit` is not a subworkflow input (`lib/galaxy_test/workflow/loop_step_inputs.gxwf.yml:75-84`). The runtime handles it as "an input only the step's when reads" (`lib/galaxy/workflow/loop_run.py:521-527`).
  - On a tool step, `valueFrom` is refused for data inputs and nested names, but **not** for a name the tool does not have (`managers/workflows.py:953-968`). That allows a computed non-tool input that only `when` reads. On a loop step the same thing is refused "yet" (`loop.py:176-181`).
  - The loop runtime decides which inputs an expression may see with the `inputs.X` regex (`loop.py:408-418`, used at `loop_run.py:580-587`).
  - A `LoopSample` keeps `when` semantics in one evaluator, `evaluate_step_expressions`, shared by plain conditionals, `valueFrom` and loops (`modules.py:483-582`). That part is good reuse: one place to add a `step_inputs` object.

### Inference (not run)

A workflow in #306's recommended form, on the loop PR as it stands:

```yaml
in:
  i1: start
  limit: {source: limit, scope: step}
when: $(inputs.i1 < step_inputs.limit)
```

- gxformat2 converts it to native `in: {limit: {scope: step}}` plus a connection.
- Galaxy saves the connection and ignores `scope`.
- `INPUT_REFERENCE` has no left boundary, so it matches `inputs.limit` inside `step_inputs.limit`. Save-time validation passes by accident, and `read_inputs` hands `limit` over under `inputs`.
- The expression is evaluated with `inputs` (and `self`) only (`modules.py:519-531`, `:572`), so `step_inputs` is undefined and the invocation should fail with `expression_evaluation_failed`.
- Export from Galaxy then loses `scope`, and #306's own lint rejects the result ("reads step_inputs.limit, but input 'limit' has no scope: step").

So the two PRs currently disagree about the recommended syntax. The legacy form (`inputs.limit`, unmarked) is what works end to end and what all of the loop PR's fixtures use.

## (c) Sequencing

Three separable pieces:

1. The marker decision and Galaxy honouring it (`scope` persisted, exported, `step_inputs` in expressions).
2. `valueFrom` on step inputs (one commit in the loop PR, `ca6cdceb24d`).
3. Loops, and rename-from-step-inputs (#25002).

### Recommended order

1. **Settle `scope: step` on #306.** It is the cheapest step and it blocks both Galaxy PRs. John already leans this way on both threads.
2. **Galaxy reads it, in the `valueFrom` PR split out of #25487.** Contents:
   - a `scope` column on `workflow_step_input` (the loop PR already carries a migration to put it in);
   - import and export through the `in` block (`managers/workflows.py:2526-2542`, `model/__init__.py:9987`);
   - a `step_inputs` object in `evaluate_step_expressions`;
   - `inputs` keeps unmarked extras for `when` only, as the legacy case.
3. **Loops and #25002 in either order**, with fixtures using marked inputs. Gate ports in the editor come from marked `in` entries; the regex stays only for legacy `when`.

### If loops land first, as is

- Legacy surface grows from "`when` on a conditional step" to: loop `when`, loop-rule `valueFrom`, step-input `valueFrom`, and `rename` if #25002 follows. mvdbeek's plan for legacy is "a special case for `when` only"; that stops being true.
- Rework later: `condition_default` and similar fixtures; `gatePort` / `unconnectedGateNames` / `LOOP_GATE_TYPES` in the client; `INPUT_REFERENCE` validation and `read_inputs` in `loop.py`; `loop.ts` `unconnectedReference`; the `_first_inputs` branch for "an input only the step's when reads".
- A released Galaxy would accept workflows whose only correct reading depends on regex inference over typed, default-only gates. Those have to stay valid forever.
- The feature is behind `enable_beta_workflow_loop`, which softens this for loops but not for `valueFrom` on ordinary steps, which is not behind the flag as far as I could see (the check at `managers/workflows.py:2546-2548` gates only `loop`).

### If the marker lands first

- Loop PR rework is small: the items in step 2 above plus fixtures. `evaluate_step_expressions` is already the single evaluator, so `step_inputs` is one change.
- #25002 rework: fixtures marked; `_referenced_step_input_values` reads marked inputs from `step_inputs`; the client's rename-port inference becomes "marked `in` entry".
- gxwf: `stepLevelConnectionKeys` shrinks to the literal legacy case; `graph-builder` types marked inputs from their source.

### Does #25002 need to precede loops?

No. They are siblings that each add an expression site. They touch the same code (`extra_step_state` in `modules.py`, `findStepExtraInputs` in the client), so whichever lands second rebases. The review branch for #25002 already extracts `ToolModule._step_input_value` to share the dispatch with `when`; the loop PR's prerequisite commits add `replacement_for_step_input_default` for the same default-fallback. Those two should converge on one helper.

## (d) Getting artificial `when`s out of `state` / `tool_state`

### Design A — finish option 3 (`scope: step` in `in`, `step_inputs` in expressions)

```yaml
steps:
  refine:
    in:
      value: start                       # subworkflow / tool input
      limit: {source: max, scope: step}  # step input
    when: $(inputs.value < step_inputs.limit)
```

- **Native:** `"in": {"limit": {"scope": "step"}}` plus the usual `input_connections.limit`. Already in #306's schema.
- **DB:** one nullable `scope` column on `workflow_step_input`.
- **Validation rule:** connection keys ⊆ tool parameters ∪ marked inputs. No expression parsing for new workflows. Tool state validates against the tool model with marked inputs removed first, rather than exempted afterwards.
- **Older Galaxy:** reads only `default` from an `in` entry and ignores other keys, so the *mark* is backward compatible. The *name* `step_inputs` is not; an older server fails at evaluation.
- **Existing workflows:** no DB migration is possible, since whether a name is a tool input depends on the installed tool. Instead:
  - runtime keeps today's rule for unmarked names, for `when` only;
  - on editor load and on export, Galaxy marks a step input `scope: step` when the module has no input of that name (`module.get_all_inputs()`), which is the same test `modules.py:3757` makes at runtime;
  - the expression text is left alone (`inputs.when` keeps working), so exported workflows still run on older servers. Rewriting to `step_inputs.when` is a later, opt-in step.
- **Editor:** "Conditionally skip" writes the mark with the gate. Ports come from marked entries, not from tokenizing the expression.
- **Loops:** fits well. Carried variables are subworkflow inputs and stay under `inputs`; loop rules can only target subworkflow inputs (already enforced), so marked inputs are loop-invariant by construction: bounds, tolerances, flags. `__when_value__` is orthogonal and can become a field on the execution slice separately.
- **Cost:** the shorthand `name: source` cannot carry the mark, so gates need the long form. Two Galaxy extensions over CWL.

### Design B — a separate step-level block in Format 2, lowering to A natively

```yaml
steps:
  refine:
    in:
      value: start
    step_in:            # name is a placeholder
      limit: max
    when: $(inputs.value < step_inputs.limit)
```

- `in` maps one-to-one onto the tool or subworkflow, so "unknown key in `in`" is a plain schema-level error and the shorthand still works for gates.
- gxformat2 lowers `step_in` to the Design A native form, so Galaxy, the DB and older servers see nothing new. Export picks one form.
- Closest to John's wish that this be "a field on the step model" rather than something inside `in`.
- Further from CWL, and one more Format 2 concept. Only worth it if the long form in A proves annoying in practice. It can be added after A without breaking anything.

### Not recommended — reference collection only

Keep everything unmarked and teach every validator to find references in `when`, `valueFrom`, `rename` and loop rules. This is what the loop PR and #25002 do today. It needs the regex in five or more places, cannot handle dynamic access, and John has already said he prefers the explicit mark.

## Unresolved questions

- Accept option 3 on #306 as is, or `scope: step` alone with expressions still reading `inputs`?
- Should Galaxy reject `step_inputs` / `scope` at save until it supports them, so the pinned gxformat2 cannot produce workflows that fail at run time?
- Is `valueFrom` on ordinary steps meant to ship outside the beta flag?
- Should unmarked extras be legal in `valueFrom` and `rename` at all, or legacy for `when` only?
- Mark legacy gates on export automatically, or only on editor save?
- `valueFrom` on a name the tool does not have: intended (computed gate) or an oversight in `_check_step_input_value_from`?
- Does a marked input get a declared type (`type: boolean`), which is why mvdbeek chose `scope` over `type`?
- Design B: wanted, or is the long form in `in` fine?
- `__when_value__` in per-job state: in scope for this cleanup or a separate change?
