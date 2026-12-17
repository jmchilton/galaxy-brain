# Re-scope debrief

On 2026-12-17 the [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended a modest expansion. I kept the original scope as [`issue_25451_runtime_output_filters_alt_original_scope`](alts/original_scope.md) at `09ae206e15e`, which includes the [Codex review](earlier_drafts/1/codex_review.md) fixes, and implemented the expansion on the branch.

## What the expansion added

1. **The outputs preview says when a mapped output may have null elements.** `ImplicitOutputPlan` carries the RUNTIME decision into `ToolOutputPreview.elements_may_be_null`, and the tool form says "some elements may be null".
   - The preview leaves `format` unset only when the first job drops the output and the output's format comes from job inputs. A literal format stays known.
   - Commits `1a02e49f39f` and `99b4b0abbc0`.
2. **The editor sends a step's connections and refreshes outputs when they change.**
   - Form edits send `input_connections` and `in`, and an inserted step sends `{}`, so an unconnected optional dataset counts as absent while editing, as it does after a reload.
   - An explicit `refresh_outputs` request returns only `outputs`. The client sends it for steps whose `outputs_depend_on_connections` flag is set, when their connected inputs change. That covers undo and redo, deleted upstream steps, and duplicated selections.
   - Results that went stale while the request was in flight are re-requested.
   - Workflow outputs on outputs a refresh hides are kept, and shown as invalid like connections.
   - Commits `fea0573a390`, `45766c07092`, `49eb9633463`, `daa23fe4faf` and `be78f955222`.
3. **A parameter's step default counts as a known value.** It is the raw value the job gets; only dataset step defaults stay unknown.
   - An unconnected `default: false` no longer offers an output every job drops.
   - Commits `2bad5a8f9a3`, `6767170bcee` and `eac21d7a874`.

The placeholder fix described below is a fourth piece of work, not part of the scope evaluation.

## Reviews

Every phase had its own review, and a final review covered the whole re-scope:

- [phase 1](subagents/normal_review_rescope_1.md);
- [phase 2](subagents/normal_review_rescope_2.md);
- [whole re-scope](subagents/normal_review_rescope_full.md).

The reviews' fixes:

- **Phase 1:**
  - `format` is unset only when the format comes from job inputs;
  - the description of discovered collections is corrected.
- **Phase 2:**
  - workflow outputs are kept across refreshes;
  - only flagged steps refresh;
  - the refresh request is explicit and runs `check_and_update_state`;
  - stale results are re-requested;
  - `pendingFormData` is cleared on load.
- **Whole re-scope:**
  - step defaults are the raw values jobs get, not decoded form values;
  - duplicated selections are refreshed;
  - the `apply_step_defaults` rename;
  - a shared format helper.

## Found along the way

The null placeholders of #25260 render the output label and follow its structure. A label or `structured_like` that reads state the filter guards crashes job creation. This branch reaches that code more often, so I'm fixing it here and noted it on the [#25260 review record](../../../reviews/active/25260/index.md).

## Tests

- **Broad API regression at `daa23fe4faf`:** 270 passed. It covered workflows, tools, the outputs preview, `build_module`, extraction and YAML workflows: every test matching filter, skipped, when, conditional, default, runtime, build_module, editor, map_over, refactor, preview or subworkflow.
- **Later commits:**
  - targeted API runs: `build_module` 17, default 43, preview 35;
  - unit: 462 passed;
  - vitest: 460 in the editor directory.
- No Selenium or browser check yet; screenshots come with re-hardening.

## Behaviour changes for the PR text

- **Workflow outputs on missing outputs** now show as invalid terminals and persist until unticked. Before, the next edit dropped them silently. This also applies to missing-tool steps and to outputs removed by a tool upgrade.
- **A newly inserted tool step** hides outputs whose filter tests whether an unconnected dataset is present, until that input is connected. A reload already did the same.
- **`build_module` accepts `input_connections`, `in` and `refresh_outputs`.**

## Size

The original scope plus the re-scope is about 1,800 changed lines on top of #25260. The whole-re-scope review suggested a natural three-PR stack:

1. **Core plus step defaults** (server).
2. **The outputs preview.**
3. **Editor connections**, which depends on 1.

That split is for the re-hardening scope evaluation and John to decide.
