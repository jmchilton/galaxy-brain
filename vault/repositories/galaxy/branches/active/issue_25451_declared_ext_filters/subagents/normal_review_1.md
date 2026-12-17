# Normal review 1

Run via Opus 5.5 at default effort, on `df8c93e6472..0dbf41feebb`.

The review found no high-severity bug. The editor and the invocation compute declared formats from the same stored step, and every fallback leaves the input unknown, which is the safe direction. I sent these back to the implementer to fix:

- **M1:** a ChangeDatatypeAction with an empty `output_name` applies to every output.
- **L1:** expression tools.
- **L2:** the stand-in is unhashable.
- **L4:** the declared-format lookup runs only for tools that have output filters.
- **L5:** the invocation honours ChangeDatatypeActions added in the run form.
- **Abstraction:** `fixed_output_format` moves next to `determine_output_format`.
- **Minor:** a shared tool lookup, one entry point, and a test comment.

These became documentation, not code:

- **galaxy.json `ext`:** it can't be detected statically.
- **Conditional-subworkflow skips:** the effect is cosmetic.
- **L3:** tool upgrades through the refactor API now prune connections on outputs this heuristic drops.
- **M2:** `build_module` doesn't send connections, so a form edit in dada2 shows all three outputs again. The base's re-scope adds connections to `build_module`, but A would also need each upstream's identity.
- **M3, value vs complexity:** the reviewer judged it marginal. It affects one IWC step, which doesn't map, so the only effect is in the editor. John decides.

<details><summary>Findings</summary>

- **M1, `modules.py:927`:** `pja.output_name == output_name` misses `output_name == ""`. `ChangeDatatypeAction` treats `""` as all outputs when mapped over, and as the first output otherwise. Result: a null-filled `out_tabular` plus orphaned `out_txt` datasets.
- **M2:** a refresh through `FormTool.vue` → `build_module` has no connections, so every dataset input counts as unknown. In dada2_paired, a form edit on `removeBimeraDenovo` shows all 3 outputs again. If the user then connects `stable_uniques`, saves and reloads, that output is hidden and the connection dangles.
- **M3:** the cost:
  - a parameter threaded through `execute`, plus a tracker property;
  - module state (`_workflow_step`, a cache);
  - an `OutputFilterState` NamedTuple;
  - an upstream `ToolModule` built for each connection;
  - a heuristic whose failure shows up as orphaned hidden datasets.

  The benefit is two never-produced outputs hidden in one unmapped IWC step. Suggests keeping `fixed_output_format` next to `determine_output_format`.
- **L1, ways the ext can diverge:**
  - `ExpressionTool.exec_after_process` replaces an `expression.json`/`data` ext;
  - galaxy.json `ext` (`set_metadata.py:562-563`);
  - inside a skipped conditional subworkflow, inner upstream jobs without their own `when` are skipped (cosmetic).
- **L2:** the stand-in has `__hash__ = None`. Hashing it raises `TypeError`, which counts as KEEP. Make `hash()` raise `_UnknownValueRead`.
- **L3:** `refactor/execute.py:_patch_step` goes through `from_workflow_step`, so tool upgrades now drop connections and workflow outputs on outputs this heuristic drops. Irreversible; confirm and document.
- **L4:** `input_declared_formats()` runs eagerly for every tool step. Guard it with `any(o.filters ...)`.
- **L5:** the invocation can see the upstream's `runtime_post_job_actions`. Treat a run-form ChangeDatatypeAction as unknown.
- **Minor:**
  - `_step_tool` duplicates the tool lookup in `from_workflow_step`;
  - `execute` and the editor use two different entry points;
  - the comment on the test of a differing ext should say it pins a known limitation;
  - nothing tests a `when` upstream, a step default or multiple connections.

No security-sensitive issues.

</details>
