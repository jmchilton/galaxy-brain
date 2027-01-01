# Implementation debrief

**STATUS: READY.** When a failed job is rerun in its place, the workflow run, the history and the output collections now all follow the rerun. Base `release_26.0`, head `828bb2a3fe5`, 13 commits. The issue isn't filed and there is no PR.

## What changed

- **Workflow run:** the step gets the new job, and the new datasets replace the failed ones wherever the run refers to them, also around and inside subworkflows. Steps scheduled later use the new output. Before, only mapped-over steps followed a rerun.
- **History (🎯 #19918):** the new output shows in the place of the failed one, with the same number. Before, both were hidden.
- **Rerun form:** it offers to replace a failed last step: "Replace the failed job in the workflow run?" Only the job's owner sees such options. Others were refused after submitting.
- **Output collections:** all of them get the rerun's elements. Before, every second one was skipped, and elements that a tool discovers were never replaced.
- **Errors:** if the rerun can't take the failed job's place, it isn't submitted and the user sees why. Before, it ran anyway and the error was only logged.

The code for this moved out of `DefaultToolAction` into `lib/galaxy/tools/actions/rerun.py`.

## Permissions

A rerun by someone else is refused and doesn't change the run. An API test covers it, and the first commit shows that it was so before. New datasets keep their own permissions: the branch sets none.

## Scope

One expansion of two was used ([debrief](implementation_rescope_debrief.md)): the history, the form and whole collections. The [second evaluation](scope_evaluation.md) keeps the scope and asked for two small fixes for mapped-over jobs, which are in. The version before the expansion is [an alt branch](alts/original_scope.md).

**Known limits**

- Jobs that wait for elements the failed job discovered itself stay paused.
- A run that was already complete keeps its stored job counts, and its actions on completion don't run again.
- The name, tags and datatype that a mapped-over step sets are lost on a rerun, as before.
- If a first rerun leaves out an output, a second one can't replace it in the run.

## Tests

Run on the final code:

- **API:** 43 tests for reruns, resuming and replacing pass, with CI's strict check for datasets without a history.
- **Browser:** all 4 tests in `test_workflow_rerun.py` pass under Selenium. Under Playwright 3 pass, and one is skipped because it only supports Selenium.
- **Unit:** 32 tests pass in the two changed files, 20 are skipped. At least some of those need PostgreSQL.
- **Client:** 133 tests for the history, its store and the tool form pass.
- **Static checks:** `vue-tsc`, Prettier, `ruff`, `black` and `isort` pass. ESLint gives two older warnings. `mypy` reports four errors in `driver_factory.py`, only because `pyvirtualdisplay` is installed in this worktree's `.venv`.

The two fixes after the second evaluation had no separate review. Fork CI was still running at handoff, with no failures so far.

## Merging forward

- **26.1:** two small conflicts, in `ContentItem.vue` (keep `v-g-tooltip` and the new title) and `model/__init__.py` (two neighboring annotations, keep both).
- **26.2 and `dev`:** nine or ten files conflict.
  - **The old remap function changed there** and is gone here. 🔀 #25106 also updates the `tool_state` of waiting jobs, and on `dev` 🔀 #25085 doesn't copy some actions of the failed job. Carry both into `rerun.py`.
  - **On `dev`, `job_callback` runs after the remap.** Keep that order.
  - **`ToolForm.vue` was rewritten.** Add the new title and help there.
  - **`history.utilities.js`:** take `mergeItem`, without Vue's `set`.
  - **`test_workflow_rerun.py`:** use `tool_form_set_switch` instead of `_toggle_boolean`.
- **Neighbors:** `invocation_failed_jobs_text_26_0` and `invocation_paused_jobs_settled_26_0` merge without conflicts. They change what the same page says about failed and paused jobs. This branch changes which job the page gets, so after a rerun they show the new job's state.
- **Open work nearby:** the draft 🔀 #25632 (26.2) changes the check that both jobs use the same tool, which is now in `_get_job_to_replace`.

## Questions for John

1. **Is it fine that the run no longer shows that a job failed first?** The step and the outputs name only the rerun, also if its settings were changed. The failed dataset stays hidden in the history, and its job can be opened from there. Mapped-over steps already work like this. I recommend yes.
2. **Is the history change fine for a release branch?** It affects every rerun with the option, and which of several items with one number is on top. I recommend yes. The alt branch doesn't have it.
3. **Should a rerun that can't take the failed job's place be refused?** I recommend yes, as implemented. The alternative is to run it and only log the error.
4. **Is "Replace the failed job in the workflow run?" the right label?**

## Snapshot

```
created differential-review/snapshots/20270101T203358Z-hardening-828bb2a3fe52.json
  hardening @ 828bb2a3fe52 vs origin/release_26.0 (merge-base 6cb0ce242775)
  since 20270101T154626Z-implementation-c4300498a9ec:
    commits: 0 same, 1 rebased, 1 changed, 11 new, 1 dropped
```
