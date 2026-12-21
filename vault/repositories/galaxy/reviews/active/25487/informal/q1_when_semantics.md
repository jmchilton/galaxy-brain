# Q1 - does the loop `when` dovetail with the conditional `when`?

PR #25487 at `5dd764559155` (merge-base `0ef487ad97c7`). Paths are in the PR worktree. Code was read, not run.

## Verdict

**Yes, it degrades naturally. Keep the CWL `when` + `loop` syntax.** A plain conditional is the `if` and the loop is the `while` of the same guard: the same expression, the same evaluator, the same `inputs` namespace, and when the guard is false before the first round the loop skips the step through the very same skip machinery a conditional uses. Deleting `loop:` from a loop step leaves a valid conditional step whose single test is exactly the loop's round-0 test. No pro/con list of alternative syntaxes is needed.

What is *not* uniform is around the syntax, not in it. Three items are worth raising in review:

1. The editor treats a loop's outputs as always present, the runtime can skip them (null). A conditional's outputs are optional in the editor.
2. Galaxy's existing conditional UX ("connect a boolean to a `when` port") does not carry over: with a loop that idiom is a constant guard. Loops need a real expression over fed-back inputs.
3. A loop `when` is validated at save (must exist, may only read connected inputs); a plain `when` is not validated until it fails at run time.

## Verified facts

### One evaluator, one namespace

Both paths call `evaluate_step_expressions` (`lib/galaxy/workflow/modules.py:483-582`), the PR's rename/extension of dev's `evaluate_value_from_expressions`. The `$(inputs.when)` 23.0 fallback and the `when_not_boolean` failure are shared (`modules.py:569-581`).

- Conditional subworkflow step: per map-over slice, build `extra_step_state` from `step.inputs` and evaluate `value_from` then `when` (`modules.py:1271-1298`).
- Conditional tool step: same function, with tool state plus extra step inputs (`modules.py:3744-3782`).
- Loop step: `_evaluate_when` passes the round's input object with `evaluate_value_from=False` (`lib/galaxy/workflow/loop_run.py:580-587`).

```python
# loop_run.py:580
def _evaluate_when(self, inputs):
    # The step's value_from was applied once, to the first round's inputs; never on fed-back values.
    step_state = dict(read_inputs(str(self.step.when_expression), inputs).items())
    ...
    _, when_value = modules.evaluate_step_expressions(self.progress, self.step, step_state, evaluate_value_from=False)
```

Round-0 inputs are built as a plain step's would be: connections, then step input defaults, then step `value_from` (`loop_run.py:506-547`). So on round 0 the loop's `when` sees what a conditional's `when` sees. The only difference is that the loop hands the expression just the inputs it names (`read_inputs`, `lib/galaxy/workflow/loop.py:408-418`) so that it doesn't wait on datasets it never reads.

### False before the first round = a conditional skip, literally

```python
# loop_run.py:373
if loop_round.state == RoundState.NEW:
    run_first = sample.when_value is not False and self._evaluate_when(self._round_inputs(sample, 0))
    if not run_first:
        loop_round.loop_outcome = LoopOutcome.SKIPPED
```

The skipped round is still scheduled, with `when_values=[False]` (`loop_run.py:430`). That is the same argument a conditional subworkflow step passes to `subworkflow_invoker` (`modules.py:1311-1317`), so the body's tool steps get `__when_value__ = False` and produce the usual skipped `expression.json` null outputs. The loop's `last_iteration` outputs are then those of the skipped round; `all_iterations` gives empty lists (`loop_run.py:685-692`, `loop.py:324-325`).

Tests assert this: `lib/galaxy_test/workflow/loop_feedback.gxwf-tests.yml:18-30` ("No condition is true at the start, so the outputs are null and the next step sees that"), where a downstream `pick_value` step falls to its default of 42, as it would after a skipped conditional step.

This matches CWL v1.3 draft, `LoopWorkflowStep.when` (read from `common-workflow-language/cwl-v1.3` `Workflow.yml`):

> Only run the next iteration when the expression evaluates to `true`. If the first iteration evaluates to `false` the step is skipped. A skipped step produces a `null` on each output if the `outputMethod` is set to `last_iteration`, and an empty array if the `outputMethod` is set to `all_iterations`.

and CWL v1.2 `when`: "If `false` the step is skipped. A skipped step produces a `null` on each output."

### False after N >= 1 rounds = termination, not a skip

`LoopOutcome.STOP`: the outputs of the last round that ran become the step's outputs (`loop_run.py:381-386`, `lib/galaxy/schema/invocation.py:381-389`). This is the one place `when` means something a conditional cannot: the same `false` yields null at round 0 and real outputs later. It is CWL's definition ("acts as a termination condition") and is what a `while` does.

### Mapped over a collection: same rule as conditionals

Conditional: `when` is evaluated per slice, and a slice already skipped by a parent stays skipped (`modules.py:1271-1275`). Loop: each sample carries the inherited `when_value` from `slice_collections()` and evaluates its own round-0 test (`loop_run.py:273-284`, `:374`). `lib/galaxy_test/workflow/loop_mapped.gxwf-tests.yml:1-19`: element `c` runs no rounds and its element in the output list is null, exactly as CWL says for conditional + scatter ("skipped steps must be `null` in the output arrays").

### Storage and round trip

- `WorkflowStep.when_expression` is untouched; `loop` is a new JSON column next to it (`lib/galaxy/model/__init__.py:9888-9889`). Native step dict: `"when"` and `"loop"` side by side (`lib/galaxy/managers/workflows.py:2544-2548`, `:1847-1848`).
- No new "when" input is injected for a loop. Inputs that only the `when` reads use the existing mechanism: a step input connection with no subworkflow input, tolerated by a substring check on the expression (`model/__init__.py:10065-10073`, pre-existing).
- The editor says so explicitly: "Switching the loop off keeps the condition: the step is then skipped when it is false" (`client/src/components/Workflow/Editor/Forms/FormLoop.vue:232`, `:137-146`); switching it on reuses an existing `when`.

## Where it does not line up

### 1. Editor: loop outputs are not optional, runtime can null them

```ts
// client/src/stores/workflowStepStore.ts:141
/** ... A loop's condition decides when the loop stops, and skips the step only if it is
 *  false before the first iteration, so a loop's outputs count as present. */
export function outputsAreConditional(step) { return Boolean(step?.when && !step.loop); }
```

Used for output-terminal optionality (`client/src/components/Workflow/Editor/modules/terminals.ts:757`) and connection drawing (`SVGConnection.vue:84`). On dev any step with a `when` has optional outputs. So the editor lets a loop output feed a required input, and the run then delivers a skipped/null value when the guard is false at the start. CWL types this case as null. This is a deliberate convenience trade, but it is an editor/runtime disagreement of the kind Q2 asks about, and it is the only place the PR treats the loop `when` as a different thing from a conditional `when`.

### 2. "Connect a boolean" does not compose with `loop`

`FormConditional.vue:19-29` writes `when: $(inputs.when)` plus a synthetic boolean `when` port. A loop rule may only feed back a real subworkflow input (`loop.py:205-209`), so a `when` port can never change between rounds: the loop either skips or runs to `workflow_loop_max_iterations` and fails with `LIMIT` (`loop_run.py:391-394`). Nothing at save or in the form warns that the condition reads no fed-back input (inference from reading `loop.py:163-229` and `client/.../modules/loop.ts:168-273`; not run).

The boolean idiom does work when the boolean is a body input fed back from a body output (`lib/galaxy_test/workflow/loop_feedback.gxwf.yml:79-103`, "no JavaScript"). With loops enabled the form swaps `FormConditional` for a free-text "Run while" expression (`FormDefault.vue:57-67`), and gate ports of a loop accept integer/float/text as well as boolean (`workflowStepStore.ts:545-558`).

### 3. Validation is stricter for the loop `when`

A loop needs a `when`, and it may only read connected inputs or ones with a default/`value_from` (`loop.py:182-194`; mirrored in the client, `modules/loop.ts:177-185`). A plain `when` with an unconnected input is saved and fails at run time with `when_not_boolean` (`lib/galaxy_test/api/test_workflows.py:5206-5235`). The loop is the better behaviour; the check could apply to both.

### 4. Smaller differences

- Loops are subworkflow steps only (`loop.py:165-166`); `when` also works on tool steps. CWL allows `loop` on any step.
- A separate driver (`LoopRun`) persists each decision in `workflow_invocation_loop_round.loop_outcome`; a conditional subworkflow step recomputes its `when` on every scheduling pass and stores nothing.
- Step-level `value_from` is applied once, for round 0; the `when` of later rounds sees fed-back values raw (`loop_run.py:581`). Matches CWL (`loop` defines inputs "after the first one").
- CWL v1.3 models `ScatterWorkflowStep` and `LoopWorkflowStep` as separate records, so scatter + loop on one step does not appear to be expressible there (my reading of the schema; I did not find prose forbidding it). Galaxy's per-sample loop under implicit map-over goes beyond the spec, consistently with how Galaxy conditionals already behave under map-over.
- gxformat2#306 adds `scope: step` and a `step_inputs.<name>` namespace for inputs only the step's expressions read; its description says "Galaxy doesn't read `scope` yet". Today both kinds of `when` read everything as `inputs.<name>`. If that lands it should land for both at once.

## Decision aid

Keep `when` + `loop` + `outputMethod`.

- The degenerate cases hold: no `loop:` is 0-or-1 runs; `loop:` with a guard false at the start is the same skip.
- A separate `loop: {while: ...}` or `until` key would need a rule for a step that has both it and `when`. The earlier `cwltool:Loop` extension had a separate `loopWhen` and, as I recall, excluded `when`; v1.3 merged them. (From memory, not checked.)
- A dedicated loop module type would duplicate the subworkflow module's input, map-over and skip handling, which the PR reuses.
- Staying on the CWL shape keeps gxformat2 aligned with a spec others implement.

The costs of keeping it are the three items above, and all are fixable without changing syntax.

## Unresolved questions

- Loop outputs optional in editor, as conditional outputs are? Or keep "present" and accept null at run time?
- Warn/refuse a loop `when` that reads no fed-back input (always hits the limit)?
- Apply the "`when` reads only connected inputs" save-time check to plain conditionals too?
- Format2 `outputMethod` without `loop:` - rejected, ignored, or dropped? (not checked in gxformat2)
- `step_inputs.` namespace (gxformat2#306): adopt for `when` before loops ship, or after?
- Loop on tool steps later - any reason the `when` semantics would differ there?
