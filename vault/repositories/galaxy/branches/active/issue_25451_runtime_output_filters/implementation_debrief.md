# Implementation debrief

**STATUS: BLOCKED.** The second scope evaluation recommends one more expansion, so this branch is parked for John to decide whether to take it. The branch is implemented, re-scoped and re-hardened. Its head is `cb06441fb44` on `jmchilton`, stacked on #25260 at `2920c747ec5` (which includes #25201). Two optional add-ons are child branches; they're compared in [addons](addons.md).

## Decisions for John

1. **The second scope evaluation's one item** ([scope_evaluation](scope_evaluation.md)). A mapped workflow step should count a parameter as unknown when the run form or the API's `parameters` sets it to a value other than the one the editor saw.
   - Today the editor offers an output, invocation decides with the overridden value, and a connected step can fail with `output_not_found`.
   - The re-scope widened this: parameters with a step default now count as known, where before they were unknown.
   - The fix compares decoded values in `_step_unknown_inputs`, and a mistake errs toward RUNTIME, the safe direction.
   - Take it on this branch, or leave it as a follow-up?
2. **Add-ons.**
   - [addons](addons.md) recommends taking B (asserted outputs) if per-output guarantees are wanted, and holding A (declared ext).
   - Both are rebased onto `cb06441fb44` and reviewed; neither went through the full hardening process.
   - Nothing was posted to the issue; John decides what it says.
3. **Splitting.** Five options are in the scope evaluation. The whole-re-scope review suggested a stack after the refactor prelude: core plus step defaults, the outputs preview, then editor connections. The history is already ordered for that ([baseline_refactor](baseline_refactor.md)).
4. **The #25260 placeholder fix.** `69aae21fd6a` stops placeholders for dropped outputs from rendering labels or following structure, which could crash job creation. #25260 alone can hit this, so offer it on that review; it's noted on the [#25260 record](../../../reviews/active/25260/index.md).

## What the branch does

**Deciding filters.**

- Output filters are decided KEEP, DROP or RUNTIME. Reading an input that's known only when the job runs makes a filter RUNTIME. Those inputs are:
  - connected inputs;
  - mapped-over or batched inputs;
  - dataset step defaults;
  - parameters set at runtime.
- An evaluator over partially known state raises when an unknown value is read, so short-circuits work naturally.

**Where the decision is used.**

- The workflow editor hides only DROP outputs.
- Mapped tool runs and mapped workflow steps create collections for KEEP and RUNTIME outputs. Jobs that drop an output fill its element with a null (#25260).
- Collection outputs whose structure follows an absent input get an uninitialized tree of their declared type.
- The tool form's outputs preview reports `elements_may_be_null`.

**Re-scope additions** ([debrief](implementation_rescope_debrief.md)).

- The editor sends a step's connections to `build_module`.
- It refreshes tool steps' outputs when their connections change. That covers steps with `outputs_depend_on_connections`, duplicated selections, and undo/redo, but not refactors or copies.
- It keeps workflow outputs and connections on outputs a rebuild hides, shown as invalid.
- A parameter's step default is read as the raw value the job gets.

## Hardening (second pass)

| Step | Result |
|---|---|
| [Test challenges](test_challenges_debrief.md) | 5 test commits; 12 rewritten tests fail on the original scope; new Playwright test |
| [E2E polish](polish_e2e_tests_debrief.md) | Shared undo helper; connection checks; Playwright passed 3 times (Selenium not runnable here) |
| [Performance](performance_challenges_debrief.md) | Skip filter state for tools without filters (732 → 8 µs per step); one state per step; no refresh storm after refactor or copy |
| [Codex](codex_review.md) | 4 of 5 fixed: structure for RUNTIME outputs whose input is absent; workflow outputs kept; batch walk; `str()` leak |
| [Thermo-nuclear](thermo_nuclear_review.md) | Editor build logic moved into a composable; `ToolModule` connection/default bookkeeping; `unbuilt_collection_type` moved |
| [Baseline refactor](baseline_refactor.md) | Three refactors moved ahead of the feature; final tree identical |
| [Scope evaluation](scope_evaluation.md) | Modest expansion of one item → BLOCKED |
| Check branch | `make format` clean; mypy clean on changed files (only an existing `notification.py` error) |

Earlier reviews: [review 1](subagents/normal_review_1.md), the re-scope phase reviews ([1](subagents/normal_review_rescope_1.md), [2](subagents/normal_review_rescope_2.md)), the [whole re-scope review](subagents/normal_review_rescope_full.md), and the first pass's debriefs in `earlier_drafts/1/`.

## What still applies, and what remains

**Still applies.** All the reviews and hardening above apply to `cb06441fb44`. The item the scope evaluation recommends would touch only `_step_unknown_inputs` and an API test.

**Test runs.** Neither the broad API regression nor the hardening runs was repeated on the final head. Since the baseline refactor left the final tree identical to `e935618c6d8`, the runs below hold at `cb06441fb44` too.

- **Broad regression, at `daa23fe4faf`:** 270 API tests passed.
- **Targeted API runs during hardening, at `e935618c6d8`:**
  - 117 tests passed: build_module, the preview, and `test_workflows.py` filters, defaults, map-over, editor and refactor;
  - `test_tools.py -k filter` passed.
- **Unit tests:** 505 passed.
- **Vitest:** 496 passed.

**Remains.**

- **Screenshots** (`GX_PROCESS_SCREENSHOTS.md`). Hardening stopped at the scope evaluation, so this wasn't run. It should cover:
  - the tool form's "some elements may be null" line;
  - an editor output appearing on connect;
  - an invalid workflow-output terminal, including on a missing-tool step.
- **Selenium run of the new E2E test.** This host lacks zsh for the skill's script; only Playwright ran.
- **CI.**
- **#25260 merging.** This branch rebases onto whatever lands.
- **The issue comment** (`GX_PROCESS_RECORD_IMPLEMENTATION.md`). Skipped: John asked not to edit the issue while the add-ons are undecided, and the branch is BLOCKED.

## Snapshot

```
exists .../differential-review/snapshots/20261217T213130Z-hardening-cb06441fb440.json
  hardening @ cb06441fb440 vs origin/dev (merge-base 92da2033e01f)
  since 20261217T171801Z-implementation-df8c93e64726:
    commits: 5 same, 2 rebased, 2 changed, 31 new, 0 dropped
    hunks:   22 carried, 15 changed, 73 new, 7 dropped
```

The snapshot is against `dev`, so it includes #25260's commits.
