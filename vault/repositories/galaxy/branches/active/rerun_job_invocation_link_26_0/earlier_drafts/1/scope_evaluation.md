Run via Opus 5.6 at inherited effort.

# Scope evaluation

**Recommendation: one modest expansion. Show the rerun's output in the history (🎯 #19918), and offer the option for a failed last step.** Without them the fix is hard to reach or to see: a workflow that fails in its last step can't use it from the form, and the good output stays hidden in the history and missing from RO-Crate exports. Three small gaps in the same code come along: step settings lost on reruns of mapped-over steps, cached reruns, and an option shown to users who can't use it.

Reviewed at `21b69cfb065`; the reordered `0d345ac7042` has the same tree. Read from the code and the debriefs, nothing was run.

## What goes in

1. **The rerun's output takes the failed one's place in the history (#19918).** The red dataset disappears and the new one shows under the same number. This applies to every rerun with the option, also outside workflows.
   - In `remap_job_on_rerun`, stop hiding all outputs of the rerun. Hide only those that take a place in a collection:
     - **The failed job belongs to a mapped-over step or tool run:** all outputs of the rerun, as now.
     - **Any other job:** only the rerun's collections whose name the failed job has too, because the old collection stays and gets their contents. Elements are already created hidden.
   - **Don't copy `visible` from the failed output.** Releases since 21.09 hid the outputs of reruns, so a rerun that failed there would pass the bug on.
   - **Steps that hide their output on purpose** need no code: the remap copies `HideDatasetAction` to the rerun, which applies it once it succeeds. Until then the output shows, as in a first run. Outputs the tool itself hides are created hidden.
   - **Number:** give every replaced output the old `hid`. Now that happens only if a job waits for it. Only do it if both are in the same history.
   - **RO-Crate** then has the new dataset, unless the step hides it on purpose, as for any run.
2. **The rerun form offers the option for any failed job of a plain workflow step.**
   - `Job.remappable` returns a third value, such as `"job_in_workflow_run"`, if the job has a `workflow_invocation_step` and neither existing case applies. That includes tools without outputs. Mapped-over steps always have a collection, so they're offered it already.
   - `ToolForm.vue`, for that value:
     - **Title:** "Replace the failed job in the workflow run?"
     - **Help:** "The previous run of this tool failed and was part of a workflow run. Use this option to replace it, and its output(s), with this tool run."
   - The two existing labels stay, and the option stays off by default.
3. **Offer the option only to the owner of the job.** The form also opens for jobs of others that the user can see, and the server then refuses the rerun. With item 2 that would happen more often. Use the same rule as `_has_same_owner`, where the form gets `job_remap` (`lib/galaxy/tools/__init__.py`).
4. **Mapped-over steps keep the step's settings on a rerun.** Use `effective_workflow_invocation_step` in `_copy_actions_and_identifiers`. This is more than the name: tags and the datatype set in the step are lost the same way.
5. **A rerun that uses a cached job replaces discovered elements.** In `_take_over_output_collections`, also take the new collection if it's already filled with datasets that aren't in `replacements`. Write the test first. If it doesn't fail without the change, leave this item out.
6. **Keep everything that's in the branch,** including the refusal of a rerun whose remap fails, as its own commit.

**Tests**

- **API, history:** after a rerun of a plain step, the new dataset is visible with the old number, and the failed one is hidden. With `hide: true` on the step, the new one is hidden once the job is done. Extend `test_workflow_follows_rerun_of_failed_step` where possible. Also one rerun outside a workflow, as in #19918.
- **API, collections:** outputs of a rerun for a mapped-over step stay hidden. `test_workflow_resume_with_mapped_over_input` and `test_workflow_resume_with_mapped_over_collection_input` already check this, and must pass unchanged. Add the same for a plain step that makes a collection: one collection in the history, not two.
- **API, RO-Crate:** the run's export has the new dataset.
- **API, form:** `job_remap` from `build_for_rerun` for a failed last step, for its job after the rerun (no longer offered), and for another user.
- **API, settings:** name, tag and datatype on a rerun of a mapped-over step.
- **Unit:** the recorded input of another run stays the same, as one more assert in `test_replace_datasets_of_invocation`.
- **Client unit:** title and help for each of the three values.
- **Browser, one test:** a workflow fails in its last step; rerun it from the history with the new option. The new dataset shows in place of the red one, and the run's page has no failed job. Use it for the PR's screenshots.

## What stays out

- **Jobs waiting for elements that the failed job discovered:** still paused. Own issue, with discovered elements inside a mapped-over step.
- **Job counts stored at completion, on-complete actions, and runs in state `failed`.**
- **Recorded inputs of other runs** that use the failed dataset.
- **A link between the failed job and the rerun,** to show the failed attempts in the run. It needs a new column. See [questions](#questions-for-john).
- **Turning the option on by default, rerunning all failed jobs of a step (🎯 #18442), and jobs with failed metadata (🎯 #8927).**
- **Two reruns of the same job at the same moment,** and repairing older runs or datasets that are already hidden.

## Possible Decompositions

The branch adds 607 lines and removes 132: 202 and 130 in code, 405 and 2 in tests. Much of the code is the old function, moved. In landing order:

| | Piece | Needs |
| --- | --- | --- |
| 1 | Baseline tests | – |
| 2 | Refactoring: shared query for subworkflow runs, types of dependent jobs, own module for the remap | – |
| 3 | Replace failed elements in all output collections | – |
| 4 | Remap reruns with other outputs than the failed job | – |
| 5 | Refuse a rerun whose remap fails | 2 |
| 6 | Link the run to the rerun | 1, 2 |
| 7 | Expansion: show the output in the history | 2 |
| 8 | Expansion: option for a failed last step, owner check, browser test | 6, 7 |
| 9 | Expansion: settings of mapped-over steps, cached reruns | 2, 6 |

- **One PR,** reviewed by commit.
- **Two PRs:** 2 to 5, 7 and 9's settings fix the remap for everyone and close #19918. Then 1, 6, 8 and the cached reruns are about workflow runs.
- **Three PRs:** small fixes (3, 4), then the refactoring with 5, 7 and 9's settings, then the rest.

## As implemented

A workflow run points to the rerun of a failed plain step, in its steps, outputs and subworkflows. Later steps use the new output. A rerun that can't be linked is refused.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the prepared issue, and is reviewed and tested</li><li>No client changes</li></ul> | <ul><li>A failed last step can't use it from the form</li><li>The good output is still hidden in the history, and missing from RO-Crate exports</li><li>The run's page then shows green while the history shows neither output</li></ul> |

## Narrower: only the link for plain steps

Only the link itself, without the refactoring, the collection fixes and the refusal.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest diff, easy to merge forward</li></ul> | <ul><li>A step could turn green with failed elements in its collection</li><li>A rerun with other outputs would silently keep the old link</li><li>Adds more to a function that already did too much</li></ul> |

## Dropping the commit that refuses a rerun whose remap fails

Go back to logging the error and running the job anyway.

| Pros | Cons |
| --- | --- |
| <ul><li>One behavior change less on a release branch</li><li>The user always gets a job</li></ul> | <ul><li>The user isn't told that nothing was resumed</li><li>With the link, a half-done remap is worse: waiting jobs on the new output, the run on the old one</li><li>Hid two of the bugs this branch fixes</li></ul> |

**Keep it.** The user ticked the option, gets an error that says why, and can rerun without it. It's one commit, so a reviewer who disagrees can have it dropped.

## Expand: show the rerun's output in the history (#19918) – in

| Pros | Cons |
| --- | --- |
| <ul><li>Open since 2025, and reported first in 2022 (🎯 #14781)</li><li>Same function, a few lines</li><li>Maintainer's expectation in #14781: hide the failed output, show the new one</li><li>Repairs the RO-Crate without touching the export</li></ul> | <ul><li>Changes the history for every rerun with the option, not only in workflows</li><li>Mapped-over steps and collections must stay as they are</li></ul> |

<details><summary>Why it's hidden today, and the check for other work</summary>

`hide_outputs` came in 21.09 (b4f09b6efb0, "Hide all job outputs when replacing output element"). It was meant for outputs that go into a collection, but it runs for every rerun. In a plain step nothing shows the output again.

**No PR or branch for it,** checked again on 2027-01-01:

- #19918 is open, with no comments, assignee or linked PR. Its timeline only has #14781, closed as its duplicate. `dev` still hides everything.
- PR searches for both numbers, "rerun hidden", "remap rerun", "remap_job_on_rerun", "hide_outputs", "resume dependencies" and "remappable" found none.
- Local branches and records name it only in this branch's notes, its issue, the findings triage and a research request.

**Work that touches the same code:**

- 🔀 #25632, an open draft for `release_26.2` by another developer, changes the check that both jobs use the same tool. This branch moves that check to `_get_job_to_replace`. It also edits `test_actions.py`.
- 🔀 #25106 (26.2) also updates `tool_state` of waiting jobs, and 🔀 #25085 (`dev`) lets users hide outputs on the tool form. Both change the old function, so they must be carried into the new module when merging forward. The rule above works with #25085, because it hides outputs through the same action.
- 🔀 #24407 (open, 26.1) marks a collection as failed if its job fails before it writes an element. The branch takes the rerun's collection then, so they should fit. Worth a test run when merging forward.

</details>

## Expand: the rerun form for a failed last step – in

| Pros | Cons |
| --- | --- |
| <ul><li>The server side works already, only the offer is missing</li><li>The last step is a common place to fail, and the run stays "failed" for good</li></ul> | <ul><li>First client change of the branch</li><li>`dev` has rewritten `ToolForm.vue`, so label and type must be carried over by hand</li><li>Needs a browser test</li></ul> |

## Expand: mapped-over settings and cached reruns – in

| Pros | Cons |
| --- | --- |
| <ul><li>The settings are a fix of about one line. A lost datatype can affect later steps</li><li>🎯 #4172 already fixed the lost name for plain steps</li><li>With a cached rerun, the step would be green and its collection red: the bug this branch is about</li></ul> | <ul><li>Cached reruns are rare, and found by reading only</li></ul> |

## Expand: resume jobs that wait for discovered elements – out

If the failed job found its collection elements itself, jobs waiting for them stay paused after the rerun.

| Pros | Cons |
| --- | --- |
| <ul><li>"Resume dependencies" can be offered here, and then resumes nothing</li></ul> | <ul><li>The new elements exist only once the rerun is done, so this needs a second remap at that point</li><li>Nothing records by then which job was replaced: a new column, on a release branch</li><li>The rerun can find other elements, or more of them, and mapped-over steps have a fixed set of jobs</li></ul> |

The PR description should name this limit.

## Expand: stored job counts and failed runs – out

| Pros | Cons |
| --- | --- |
| <ul><li>The completion record would match the run's page</li></ul> | <ul><li>It records how the run was at completion. Galaxy's client doesn't read it, and the page counts jobs live</li><li>Mapped-over steps behave the same</li><li>Continuing a failed run means scheduling its steps again: a feature of its own</li></ul> |

## Expand: other runs that use the failed dataset – out

Their waiting jobs already get the new dataset, but the run's recorded input stays the failed one. Steps scheduled later get the failed one too.

| Pros | Cons |
| --- | --- |
| <ul><li>Jobs and recorded input of such a run would agree</li></ul> | <ul><li>The input records what the user chose for that run</li><li>A rerun in one run would change others</li><li>Rare: someone must start a run on a dataset that isn't done or has failed</li></ul> |

## Questions for John

1. **The run no longer shows that a job failed first.** Fine, as for mapped-over steps (recommended)? Showing it needs a link between the two jobs, as a later feature.
2. **Is the new label right?** "Replace the failed job in the workflow run?"
3. **Should a failed remap refuse the rerun** (recommended), or log it and run the job as before?
