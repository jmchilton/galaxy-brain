# Codex review (re-hardening)

Run via gpt-6.3-astra (Codex CLI, read-only). Codex reported reasoning effort "none".

Codex reviewed `2920c747ec5..08cfac88dcf` in a detached snapshot worktree. Its sandbox couldn't run local commands (`bwrap: loopback`), so it got the diff on stdin and read the surrounding code from the same commit on GitHub. It ran no tests.

I acted on four of the five findings:

- **#1, planning a RUNTIME mapped output.** It could raise before any placeholder existed: a `structured_like` output whose referenced optional collection is absent, and possibly a label that reads state the filter guards. Labels already fell back when rendering failed, so only the structure needed fixing: a RUNTIME collection output whose structure can't be computed now gets an uninitialized tree of its declared type, or `list` (`463ef6d667a`). Every job then drops that output, and the type matches the empty collections the jobs create. KEEP outputs still raise.
- **#2, refresh replacing a queued form edit.** The combined task applied outputs through the form-edit path, which dropped workflow outputs. Workflow outputs are now kept for outputs that disappear from any `build_module` result, as connections are, and shown as invalid (`90cc16ba6e9`). `setStepOutputs` is gone.
- **#4, `batched_input_names`.** It stopped descending at any dict with a `values` key, so it missed a batch next to a parameter named `values`. It now stops only at real batch wrappers (`3a4eae51be2`).
- **#5, `str()` of an unknown conditional.** `str(cond)` exposed the stored case. `repr`, `str` and `format` now raise, which makes the filter RUNTIME. The unknown-value sentinel gets the same treatment, since `str` of a repeat exposed it too (`4827170b980`).

Not acted on:

- **#3, conditional selectors with a step default stay unknown.** Step defaults on conditional selectors are excluded, like any `refresh_on_change` parameter. So an output filtered on such a selector is offered, and a mapped step fills it with nulls, where it could be decided. That is the safe direction: an output appears that every job drops, never the reverse. Deciding it would also mean replacing the conditional's case while computing the filter state.

<details><summary>Findings</summary>

1. P1 (certain), `lib/galaxy/tools/execute.py:886`: `plan_implicit_outputs` calls `_mapped_output_structure` for every RUNTIME output. Take a tool mapped over a dataset list, with optional collection `input1` unset, output `structured_like="input1"`, and filter `mapped.ext == 'txt' and input1`. Planning raises "Failed to find referenced collection in inputs." CONFIRMED by reading (`structure.py:197` → `sliced_input_collection_structure`). The test of the action-level fallback hands the action a ready-made element, so it never reached planning.
2. P1 (certain), `client/src/components/Workflow/Editor/Index.vue:1035`: a refresh that replaces a queued form edit applies outputs through `stepActions.updateStep`, which drops workflow outputs of outputs that disappeared. The steps:
   1. connect the optional input;
   2. label `out_2` as a workflow output;
   3. make two quick form edits;
   4. disconnect the input.

   The label is lost, and undo can't restore it. CONFIRMED by reading.
3. P1 (certain), `lib/galaxy/workflow/modules.py:2917`: an unconnected conditional selector with a step default is counted unknown (`refresh_on_change`), so a filter on it is RUNTIME rather than DROP. NOT ACTED ON: conservative, as above.
4. P2 (certain), `lib/galaxy/tools/parameters/meta.py:280`: `batched_input_names` treats any dict with a `values` key as a wrapper and stops descending, so it misses `sect|flag` next to a parameter `sect|values`. CONFIRMED.
5. P2 (certain), `lib/galaxy/tools/execution_helpers.py:174`: `_UnknownValues` inherits `dict.__repr__`, so `"'b_value'" in str(cond)` decides DROP from the stored case. CONFIRMED.

</details>
