# Thermo-nuclear code quality review

Run via Opus 5.6 at low effort, on `226213619d9`.

**Both structural findings are fixed: the remap is its own module of small functions, and it now works completely or not at all. Five smaller things were left.** One fix changes behavior: if the remap fails, the user gets an error instead of a rerun that silently didn't resume anything.

## Not acted on

- **A rerun that uses a cached job and discovers collection elements:** the old collection keeps its failed elements, because the new one is already filled and the code only takes over empty ones. Rare, older than this branch, and found by reading only. It needs its own test.
- **Rename on a rerun of a mapped-over step:** still lost. Using `Job.effective_workflow_invocation_step` in the new module looks like a small fix, but it's another behavior, and a known gap of the prepared issue.
- **Discovered elements inside a mapped-over step:** not taken over, as before this branch.
- **Two ways to update an output collection** (replace its elements, or take the rerun's collection): always taking the new collection would be simpler, but jobs that wait for a part of a nested collection refer to the old elements and would keep the failed ones.
- **`WorkflowInvocation.replace_datasets`:** fine as it is. It's in the right layer, and its list of three tables is clearer than three methods.

<details><summary>Full review</summary>

**Verdict on the branch as it was: not approvable, for two reasons.** What it does is right, but it added more jobs to a function that already had too many, and relied on an error handler that hides failures.

### 1. `_remap_job_on_rerun` did everything: fixed

About 100 lines did six things: check the old job, copy its actions, resume waiting jobs, hide outputs, replace collections, and link the workflow run. It was a method of `DefaultToolAction`, in a file of 1358 lines, but used nothing of the class. The branch added two more blocks and a condition in the middle of a loop.

Now `lib/galaxy/tools/actions/rerun.py` has one function per job, and a main function that lists the steps. `actions/__init__.py` is about 140 lines shorter. Things that went away with the move:

- **Two maps of the same thing:** waiting jobs were given `out_data[name]`, everything else used `remapped_hdas`. All use one map now. The check for outputs the rerun lacks went away with it, because the loop only goes over replaced outputs.
- **The owner check, written twice:** for the old job and for each waiting job, each with a branch for anonymous users. Now one function. It compares with the user or session of the rerun's job, which are set from the same request, so the rule is the same.
- **The loop over all jobs of a mapped-over step,** once for each output collection, to find the failed one. The failed job has a direct link to its place, so this is one assignment now, next to the one for a plain step. The two kinds of step can be compared at a glance.

**Merging forward:** `dev` changed two parts of the old method: which actions are copied, and `tool_state` of the waiting jobs. Both have to be carried into the new module by hand, into `_copy_actions_and_identifiers` and `_resume_dependent_jobs`. `issue_25451_asserted_outputs` changes the same code too.

### 2. Errors were swallowed halfway: fixed

Any error was logged and the rerun went on. The user wasn't told. What had been changed until then was kept: `Job.resume` committed after each waiting job, and the caller committed the rest. So a run could have some of its jobs resumed and the step still on the failed job. The codex finding about other outputs was one such case, and it stayed hidden for that reason.

- **One transaction:** the commit before the remap is a flush now, which is all it was for, and resuming a job no longer commits.
- **Errors reach the user:** the rerun is rolled back, and the tool form shows the error. The user can turn the option off and rerun anyway.
- **The rollback is explicit,** because callers commit after an error, for example to store that a tool request failed. This also covers the older checks for the wrong tool or user.
- **A side effect, from reading the code:** a job that waits for two outputs was resumed and committed after the first one was replaced. It could start with the second input still failed. That can't happen anymore.

The flush can't block the numbering of history items, which uses its own database connection: the items have their numbers by then.

### 3. A wrong type hid behind the untyped code: fixed

`DatasetInstance` said that the jobs using any dataset are linked through the associations of library datasets. With the new functions typed, mypy complained. Each kind of dataset now names its own association.

### Tests

- **New unit test:** `test_failed_remap_changes_nothing` lets the last step fail and checks that the waiting job, the old output and the list of jobs are as before, and that a second try works. It fails without the change.
- **API tests:** the 18 for reruns, resuming and output collections pass, and so does `test_rerun_exception_handling`. On SQLite and on PostgreSQL.
- **Linters and mypy:** clean.

### Checked, no finding

- **File sizes:** no file crosses 1000 lines. `model/__init__.py` was far above it already, and the two additions belong to `WorkflowInvocation`.
- **`_select_recursive_invocation_ids`:** a real second use, no wrapper for its own sake.
- **Tests:** helpers are used more than once, and the workflows are in the fixtures file.

</details>
