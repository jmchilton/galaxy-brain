Run via Opus 5.6 at high effort.

- [x] What does the user see when it fails? If the rerun can't take the failed job's place, it isn't submitted and the tool form shows the error.
  <details>

  - **Known reasons**, such as another tool or a job of another user, have their own message, for example "Cannot remap job dependencies for job not created by current user." The form stays open and shows it in a dialog titled "Job submission failed."
  - **Unexpected errors** show in a dialog titled "Job submission rejected.", as "Error executing tool with id ...". Before, they were only logged and the rerun started anyway.
  - **Nothing is half done:** the changes are rolled back (`DefaultToolAction.execute`). `test_failed_remap_changes_nothing` checks that no job is added, and that the waiting job and the failed dataset stay as they were.
  - **What the user can do:** rerun without the option.
  - **Fewer refusals:** the form only offers the option to the owner of the failed job.
  - No test checks the dialogs themselves. This was read from `ToolForm.vue`, where the branch doesn't change the error handling.
  </details>

- [x] Is the diff free of unrelated or stale generated changes? Yes!
  <details>

  All 15 files were checked. No generated file is changed. These are the changes whose reason isn't obvious:

  - **`dependent_jobs` in `model/__init__.py`:** only the type annotations moved. `rerun.py` uses the relationship of history datasets, which had the type for library datasets.
  - **`_select_recursive_invocation_ids`:** taken out of an existing method, and used again by `replace_datasets`.
  - **`Job.hide_outputs`:** removed, because nothing calls it anymore.
  - **Tooltip in `ContentItem.vue`:** "Show converted items" is now "Show hidden items with the same number", because a replaced failed dataset is listed there too.
  - **`_toggle_boolean` in the browser test:** renamed, because the new test also uses it for the tool form. It now waits for the switch to stop moving.
  </details>

- [x] Are unit tests not just testing the literal implementation? Yes, they check results. One also counts SQL statements, and one makes an internal function fail.
  <details>

  - **`test_replace_datasets_of_invocation`** checks which datasets the run and another run refer to afterwards. It also expects exactly 3 `UPDATE` statements, so that the number doesn't grow with the number of datasets. That assertion depends on the implementation.
  - **`test_failed_remap_changes_nothing`** patches `_take_over_workflow_step` to raise an error, because it's the last step. What it checks is the state in the database, and that a second try works.
  - **`test_failed_mapped_over_job_without_outputs_is_remappable`** checks the value that the form gets.
  - **`historyItemsStore.test.ts`** uses the real store and checks which item is shown and what is below it.
  </details>

- [x] Are baseline tests in their own leading commits (if applicable)? Yes.
  <details>

  `345aa6dc8cc` is the first commit and only touches tests. It shows that a rerun by another user is refused and doesn't change the run. The three refactoring commits come next. Every other new test is in the commit of the change it tests. Two corrections from polishing come last, each with its test. The first fixes a mistake in `7d1c678a535`, and isn't folded in because the branch was already pushed.
  </details>

- [x] Are the comments free of excess archeology? Yes.
  <details>

  Every added comment and docstring was checked. They explain the order of steps, why a list is copied, why an id is set instead of the job, which outputs stay visible, or what a test case stands for. Comments that came along with moved code are unchanged, or nearly so. What was wrong before is only in the commit messages.
  </details>

- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

- [x] Which existing workflows change behavior (if any)? None when they are run. A run changes only if a failed job in it is rerun with the option to replace it.
  <details>

  After such a rerun:

  - **Plain steps** get the new job and its outputs, as mapped-over steps already did. The run no longer names the failed job.
  - **Steps scheduled later** use the new output instead of the failed one.
  - **Output collections** get the elements of the rerun, for all outputs of the job. The exception is a mapped-over tool that discovers its elements.
  - **The history** shows the new output with the number of the failed one. This also applies to reruns outside of workflows.
  - **A failed last step** can now be replaced from the rerun form.

  Runs in which a job was already rerun aren't updated.
  </details>

- [x] Who hits this in practice and what is the evidence? Anyone who reruns a failed job with "Resume dependencies from this job?". One user reported the history part twice, and we found the workflow part ourselves.
  <details>

  - **History:** 🎯 #19918 (24.1) and 🎯 #14781 (22.01, seen again on usegalaxy.eu, closed as a duplicate) are from the same user, with recordings. The older one is about a workflow.
  - **Workflow run:** found while working on Galaxy, and reproduced through the API on `release_26.0` and `dev`. The issue for it is prepared, but not filed.
  - There are no numbers on how often the option is used.
  </details>

- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: only linking the run to the rerun, or keeping the failed job in the run.
  <details>

  - **Only link the run, without the history and the form:** the run would turn green while the history shows neither output, and a failed last step couldn't be replaced from the form. This version is kept as a branch, in case the other changes are unwanted in a release branch.
  - **Keep the failed job in the run and store which job replaces it:** needs a new column, and everything that reads a step's job or outputs would have to follow it.
  - **Replace the job only once the rerun has succeeded:** the run wouldn't show that the step is running again, and mapped-over steps already switch on submission.
  - **Existing approach:** the branch extends what mapped-over steps already did, instead of adding a second mechanism.
  </details>
