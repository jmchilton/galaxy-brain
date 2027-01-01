# Implementation debrief

**STATUS: READY.** The workflow invocation page now says when jobs failed, and its **Debug** tab names the right steps. Base `release_26.0`, head `ae423c86e61`, five commits. The issue isn't filed and there is no PR.

## What changed

- **Progress bar:** "1 failed, 8 of 8 jobs finished." instead of "8 of 8 jobs complete." Deleted jobs are named separately: "1 failed, 2 deleted, 8 of 8 jobs finished." Runs without failures keep the old text.
- **Debug tab, subworkflows (first expansion):** it also lists subworkflow steps that have failed or deleted jobs. Before, a run that only failed inside a subworkflow listed nothing.
- **Step lookup (second expansion):** the page finds steps by `order_index`, not by position. Before, if a step never started, every step after it showed another step's jobs. This is a backport from `dev`.

The reasons for the base, the wording and the deleted jobs are under "Decisions" in [index.md](index.md).

## Scope

The [third evaluation](scope_evaluation.md) recommends the scope as it is. Left out:

- **The graph and Steps tab still say "queued" for a failed subworkflow.** That's #23226, assigned to ahmedhamidawan.
- **Paused jobs count as running,** so the Debug tab is missing and polling never stops. Tracked separately.
- **After a failed job in a subworkflow is rerun,** the bar can still say "1 failed" until the page is reloaded.
- **One label in `WorkflowInvocationStep.vue` is still looked up by position.** It is rarely wrong, and fixing it conflicts with 26.1 and 26.2.

## Tests

Run on the final code:

- **E2E:** all 4 tests in `test_workflow_invocation_details.py` pass under Playwright and Selenium. Two are new and one is extended.
- **Unit:** the 29 tests in the invocation component directories pass, 5 of them new. Only unit tests cover the "deleted" wording.
- **Static checks:** `vue-tsc`, Prettier, `black`, `isort` and `ruff` pass. ESLint gives two warnings and no errors. `mypy` has no errors in the changed files; it reports four in `driver_factory.py`, only because `pyvirtualdisplay` is installed in this worktree's `.venv`.

The commits were reordered during that run without changing the code. Fork CI on `ae423c86e61` hadn't finished at handoff.

## Merging forward

- **26.1:** clean.
- **26.2:** one small conflict in `WorkflowInvocationFeedback.vue`. Keep 26.2's two lines and change the first lookup to `findInvocationStep(Number(index))`.
- **`dev`:** five files conflict. Keep `dev`'s step lookups, call `jobsProgressText()` from `useInvocationProgress.ts`, and keep the Debug tab's subworkflow part, which `dev` lacks.

## Questions for John

1. Is "1 failed, 8 of 8 jobs finished." the wording you want?
2. One PR, or the three listed in the [scope evaluation](scope_evaluation.md)? The commits are already in that order.

## Snapshot

```
created differential-review/snapshots/20270101T002437Z-hardening-ae423c86e614.json
  hardening @ ae423c86e614 vs origin/release_26.0 (merge-base cbdbf29e0cb3)
  since 20261231T231135Z-implementation-3b2b73e7159c:
    commits: 2 same, 0 rebased, 2 changed, 1 new, 0 dropped
    hunks:   12 carried, 3 changed, 9 new, 3 dropped
    changed 9997b5ba48b3 Say in the invocation page's jobs progress bar how many jobs failed (2 differing hunks)
    new     30d64461145d Find invocation steps by order_index on the invocation page
    changed ae423c86e614 List subworkflow steps with failed jobs in the invocation page's Debug tab (4 differing hunks)
```
