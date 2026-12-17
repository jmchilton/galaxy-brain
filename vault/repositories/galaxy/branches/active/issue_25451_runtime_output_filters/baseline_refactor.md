Run via Opus 5.5 at default effort.

I added three refactor commits to #25260's code, ahead of the feature. They come right after the baseline tests commit. They name output planning's filter and format checks, share the editor's undo-latest-change Selenium step, and move the editor's form-edit `build_module` queue out of `Index.vue` into `useStepModuleBuilds`. I rebased the feature commits on top of them. The branch's final tree is byte-identical to the old head `e935618c6d8`.

## New history

`2920c747ec5..cb06441fb44` (35 commits; the old range had 31):

| New | What |
| --- | --- |
| `96436641b92` | Baseline tests, unchanged and still first |
| `3d23e6e6b1d` | **Refactor:** name output planning's filter and mapped output format checks |
| `ec846d69211` | **Refactor:** share the workflow editor's undo-latest-change step |
| `5ac5ae6fffc` | **Refactor:** move the workflow editor's step module builds out of `Index.vue` |
| `5cbd4b751af`..`cb06441fb44` | The 30 feature commits that followed the baseline tests, rebased in their old order |

## The refactor commits

1. **`3d23e6e6b1d`, output planning (`lib/galaxy/tools/output_planning.py`).** The commit adds three helpers:
   - `OutputPlanner.creates(output)`, which `included_outputs` and `excluded_outputs` now read;
   - `_actions_change_format(output)`, which `known_format` reads;
   - `_implicit_output_format(plan, job_planner)`, which `planned_implicit_outputs` reads in place of its inline condition.

   These were the base-applicable parts of the feature commits `1a02e49f39f`, `6767170bcee` and `e935618c6d8`. Behaviour on #25260 is unchanged.
2. **`ec846d69211`, Selenium.** It adds `NavigatesGalaxy.workflow_editor_undo_latest_change` and uses it in the existing subworkflow-upgrade undo test. Before, this was part of `08cfac88dcf`.
3. **`5ac5ae6fffc`, workflow editor client.** It creates `composables/useStepModuleBuilds.ts` holding #25260's `onSetData`, which is the per-step `build_module` queue and its `updateStep`. `Index.vue` calls `useStepModuleBuilds(stateStore, stepActions)` once.
   - The composable has its own `LastQueue`. `LastQueue` keeps queue, pending and throttle state per key, and the keys are still step ids, distinct from the `"default"` key `loadCurrent` uses. So edits queue exactly as before.
   - Before, the extraction happened late, in `4bc439b997f`, after six feature commits had grown the logic inside `Index.vue`.

## How the feature commits changed

Commits that don't touch the three refactored areas only got new ids. The others now build on the helpers:

- **Output planning.**
  - `83823366cdf` (was `1a02e49f39f`) and `095e5a3c236` (was `99b4b0abbc0`) add their null-element clause inside `_implicit_output_format`, not in the inline condition.
  - `3a5e1ea4bcd` (was `6767170bcee`) no longer introduces `_actions_change_format`.
  - `cb06441fb44` (was `e935618c6d8`) now only moves `unbuilt_collection_type`. Its message drops "and name the mapped output format decision".
- **Editor client.** The client logic that six feature commits added to `Index.vue` now goes into `useStepModuleBuilds.ts` at each of those commits. Those commits are `3e914651bb9`, `8c72ae5d44d`, `1903c200297`, `3ee58dc05de` and `e143a8db01a` (were `45766c07092`, `daa23fe4faf`, `be78f955222`, `1aa94614419` and `90cc16ba6e9`). The logic is the pending form values, the refresh, the connection watcher and `withoutOutputRefreshes`.
  - `Index.vue` reaches its final content at `3ee58dc05de`.
  - The old extraction commit `4bc439b997f` shrinks to `f9165cd265b`, "Split a step's module rebuild into its form-edit and refresh paths". It only splits `rebuildStepModule` into `applyFormData` and `refreshOutputs`.
- **Selenium.** `f6d5d3fa4a8` (was `08cfac88dcf`) only adds the connection checks and uses the shared step. Its new message is "Check connections in the output filter E2E test, and undo with the editor's shared step".

I compared every rewritten commit with its original. Each pair differs only in `output_planning.py`, `Index.vue`, `useStepModuleBuilds.ts`, `navigates_galaxy.py` and `test_workflow_editor.py`, and only until each file reaches its final content:

- the Selenium files at `f6d5d3fa4a8`;
- the client files at `f9165cd265b`;
- `output_planning.py` at `cb06441fb44`.

## Old to new commit ids

```
29cb8dfcdd9 -> 5cbd4b751af   b4eae0be4f5 -> d27eb20e0fc   8005a78deef -> 8deb07c7cf8
defd9516828 -> 156ae72bf38   09ae206e15e -> 6a8afd02241   1a02e49f39f -> 83823366cdf
fea0573a390 -> 28568d10cd9   45766c07092 -> 3e914651bb9   99b4b0abbc0 -> 095e5a3c236
2bad5a8f9a3 -> a87774048ae   49eb9633463 -> 8dda30b414e   daa23fe4faf -> 8c72ae5d44d
be78f955222 -> 1903c200297   6767170bcee -> 3a5e1ea4bcd   eac21d7a874 -> 47acd232fbb
a54ca1db46b -> 69aae21fd6a   2d6c1b441d7 -> 674382a573f   badadb8a671 -> 28b77ab77f5
b703db7b20b -> 530e48c5b15   a26b9df0802 -> a73423019ff   4eacc3f7071 -> 92ed4c14b7c
08cfac88dcf -> f6d5d3fa4a8   d2016b0c4d4 -> 34b225a2a24   1aa94614419 -> 3ee58dc05de
90cc16ba6e9 -> e143a8db01a   463ef6d667a -> 65de54c5151   3a4eae51be2 -> 5b72edb5548
4827170b980 -> 0f77cb0dd03   4bc439b997f -> f9165cd265b   742fb29c02c -> a3898944da0
e935618c6d8 -> cb06441fb44
```

The original alt branch `issue_25451_runtime_output_filters_alt_original_scope` at `09ae206e15e` is untouched.

## Child branches

Both `issue_25451_declared_ext_filters` and `issue_25451_asserted_outputs` currently fork from the old `a54ca1db46b`, now `69aae21fd6a`. To move their own commits onto the rewritten branch, run this in each child's worktree:

```
git rebase --onto cb06441fb44 a54ca1db46b
```

Expect the same conflicts as when rebasing onto `e935618c6d8`, since the final tree is the same. Child changes to the editor's build logic in `Index.vue`, if any, belong in `useStepModuleBuilds.ts`.

## Not moved

- `populators.build_module(**extra)` and the `batched_input_names`, `decide_outputs`, `output_filter_state` and `outputs_depend_on_connections` additions are new feature surface. Nothing on #25260 calls them.
- `filter_output` becoming a wrapper of `decide_output` needs the `RUNTIME` decision to mean anything.
- The placeholder fixes in `tools/actions/__init__.py` (`a54ca1db46b`) are bug fixes to #25260, not refactors. They are noted on the #25260 review record.
- `ToolModule`'s `connected_input_names` and `step_input_defaults` (`742fb29c02c`) only serve the output filter state.

## Tests

At the refactor tip `5ac5ae6fffc` (#25260 plus the baseline tests plus the three refactors):

- unit `test/unit/app/tools/test_tool_action_outputs.py` and `test_actions.py`: 53 passed;
- API `lib/galaxy_test/api/test_tool_outputs_preview.py`: 16 passed;
- vitest `src/components/Workflow/Editor/` and `src/stores/workflowStepStore.test.ts`: 461 passed;
- `vue-tsc --noEmit`: one error, in `ToolFormOutputs.test.ts`. It comes from a stale, gitignored `client/packages/api-client/dist` built from a later commit, not from these changes.

On the rewritten client commits:

- vitest of `Index.test.ts` (and `buildModule.test.ts` where present) passed at `3e914651bb9`, `1903c200297` and `3ee58dc05de`;
- the whole editor directory and the step store passed at `8c72ae5d44d` (470) and `e143a8db01a` (477).

ruff, black, prettier and eslint are clean on every file I resolved by hand. eslint reports only the existing warnings in `Index.vue`.

I didn't run the Selenium test. The helper is moved without change.

The final tree equals `e935618c6d8`, so the earlier full-branch test runs still apply.
