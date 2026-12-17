# Normal review: the whole re-scope

Run via Opus 5.5 at default effort, on `09ae206e15e..daa23fe4faf`, after the fixes from both phase reviews. The reviewer found the three phases coherent and no regressions from the fix commits. Vitest (86 tests) and `test_output_filter_decisions.py` (45 tests) passed; API tests weren't run.

Sent back for fixing:

- **Finding 1, step defaults decode differently in the editor and the job.** The editor reads text `7` as `"7"`; the job gets `7`. Either count a default as known only when decoding leaves it unchanged, or use the job's value on both sides.
- **Finding 2, duplicate selection.** Its copies keep outputs computed with links that were dropped. Refresh new flagged steps.
- **Finding 5, minor:**
  - remove the unreachable `isinstance` check;
  - document `refresh_outputs`' response shape;
  - rename `add_step_defaults_given_at_runtime`;
  - share a helper between `_format_follows_inputs` and `known_format`.

Not acted on:

- **Finding 3, invalid workflow-output terminals.** Workflow outputs on missing outputs now show as invalid terminals everywhere, including missing-tool steps, tool upgrades and read-only graphs, and they persist until unticked. This is deliberate, and the PR text will mention it. The missing-tool rendering should be eyeballed in screenshots.
- **Finding 4, `parameters` overrides at invocation.** These aren't counted as unknown. That predates this branch, and base Galaxy behaves the same for unmapped steps.
- **A split into three PRs:** core plus step defaults, the outputs preview, then editor connections. It goes in the scope evaluation and the hand-off for John to decide.
- **Test redundancy:**
  - `buildModule.test.ts` is already cut down to the refresh-payload and key checks;
  - one `build_module` refresh API test overlaps another.

  Both are minor and I left them.

<details><summary>Findings</summary>

1. **Medium-low, `modules.py` `step_parameter_defaults` (~2898).** The editor round-trips defaults through `params_to_strings`/`params_from_strings`. Jobs get the raw `default_value` from `compute_runtime_state(replace_default_values=True)`, and both `plan_implicit_outputs` and the job filters see it unconverted. Take a mapped step with a text default of `7` and a filter `== '7'`: the editor says KEEP, the invocation says DROP, no collection is created, and the downstream step fails. Before phase 3 this case was RUNTIME, which is safe.
2. **Medium-low, `Index.vue` watcher (~1066-1092) and `model.ts` `fromSimple(appendData)` (~88-107).** Duplicate selection drops links from outside the selection, and the copies' new ids are never refreshed.
3. **Low.** `Node.vue` (~333-357) and `workflowStepStore.ts` (~287-300) are a visible change outside refresh-hidden outputs. Missing-tool steps show red workflow-output terminals. Stale outputs left by a tool upgrade persist. `WorkflowGraph` previews show them too. Undo of a form edit still doesn't restore dropped workflow outputs; that predates the branch.
4. **Low, existing problem.** The `step_updates` overrides in `parameters` aren't counted as unknown. Phase 3 widens this to parameters that have step defaults.
5. **Low, abstraction.** `refresh_outputs` gives `build_module` a second response shape from an untyped payload. The `isinstance` check is unreachable. `outputs_depend_on_connections` is broader than its name but correct.

Checks the reviewer confirmed:

- **Editor and invocation agree** apart from findings 1 and 4. The paths traced were load, form edit, insert, refresh and invocation, with these combinations: connected plus default, RuntimeValue plus default, `refresh_on_change`, non-current conditional cases, and repeats.
- **The flag stays current** through load, insert, form edit, tool version change, undo/redo, single duplicate and refactor. Duplicate selection is the exception (finding 2).
- **The queue and stale-check logic is sound.**
- **Phase 1 matches `precreate_output_collections`.**

Size: about 1,700 changed lines on top of #25260. The natural three-PR stack is core plus step defaults, then the preview, then editor connections, which depends on the core.

Minor:

- The watcher re-serializes on every drag frame.
- RUNTIME outputs aren't marked in the editor; that's a follow-up.
- The tests are good overall. What was missing: a typed default, and duplicate selection.

</details>
