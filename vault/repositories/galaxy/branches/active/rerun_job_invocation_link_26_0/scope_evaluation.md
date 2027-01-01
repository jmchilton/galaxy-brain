Run via Opus 5.6 at high effort.

# Scope evaluation (second)

**Recommendation: keep the scope, and close two small gaps in code the branch already rewrote.** A rerun of a mapped-over job should show an output that has no place in a collection, and the form should also offer the option for a failed mapped-over job without outputs. Nothing should be taken out, and nothing larger added.

Reviewed at `7fb961b2024` (13 commits). Read from the code and the records; nothing was run. The [first evaluation](earlier_drafts/1/scope_evaluation.md) was at 8 commits, before the [expansion](implementation_rescope_debrief.md).

**Outcome:** both gaps are closed at `828bb2a3fe5`, each with a test that fails without its fix (an API test and a unit test). The commit ids below are those of the evaluated version.

## What goes in

1. **Show additional outputs of a rerun for a mapped-over job.** Today all its outputs are hidden, also one that the failed job didn't have and that is therefore in no collection. The user gets a result they can't see: the complaint of 🎯 #19918, which the branch otherwise fixes.
   - In `_take_over_places_in_history`, use one rule for both kinds of jobs: hide the rerun's datasets and collections whose name one of the failed job's collections has, in the same history. A mapped-over job is linked to its collections by output name, so the special case for it goes away, and nothing else in 26.0 calls `Job.hide_outputs`.
   - **Side effect:** a mapped-over job that is rerun in another history then shows its outputs there, as other reruns already do.
   - **Test (API):** map `output_filter_with_input` over a list, then rerun one job with `produce_out_1` on. `out_1` is visible and `out_3` isn't. The existing tests for mapped-over steps must pass unchanged.
2. **Offer the option for a failed mapped-over job without outputs.** In `Job.remappable`, use `effective_workflow_invocation_step` instead of `workflow_invocation_step`. The server already replaces such a job, and the new label fits. One more assert or a small test, if a test tool without outputs fits; otherwise a unit test.

If item 1 turns out to need more than the one rule, leave it out and name the limit in the PR. Neither item should hold up the branch.

## Possible Decompositions

The branch adds 1059 lines and removes 187: 322 and 180 in code, 737 and 7 in tests. In landing order:

| | Piece | Commits | Added lines | Needs |
| --- | --- | --- | --- | --- |
| A | Refactoring: the remap gets its own module, dependent jobs are typed | `bdec757ccbe` `7d1c678a535` | 139 | – |
| B | Small fixes: all output collections, other outputs, refuse a rerun that can't be linked | `a23cbb20fda` `1a50a27bc9f` `8cf1c448320` | 130 | A |
| C | History panel: the visible one of several items with a number is on top | `f62e22399ce` | 101 | – |
| D | Rerun's output in the failed one's place (🎯 #19918) | `42732609373` | 83 | B, C |
| E | Collections follow the rerun | `c0ea132f352` | 129 | D |
| F | Workflow run follows the rerun | `345aa6dc8cc` `8b6184c3b8c` `c68ddaa5dbd` | 338 | E |
| G | The form: only for the owner, and for a failed last step | `2209f3431b7` `7fb961b2024` | 183 | D, F |

"Needs" is the order in which the commits build on each other, not a check that each piece passes alone. In code, the first commit of G needs only A.

- **One PR, reviewed by commit.** The story is one: a rerun takes the failed job's place everywhere.
- **Two PRs, by topic:** A to E fix reruns in general and close #19918. F and G are about workflow runs and close the prepared issue.
- **Two PRs, by client and server:** C alone, as a client fix with its own reviewers, then the rest. C must land first, or an open history keeps showing the failed dataset.
- **Three PRs, by risk:** A and B (no change to what a successful rerun shows), C to E (history and collections), F and G (workflow runs).
- **By release:** everything except the last commit as bug fixes on 26.0, and the offer for a failed last step on `dev`. That leaves the fix for a failed last step reachable only through the API in 26.0 to 26.2.

## As implemented

A rerun that replaces a failed job takes its place in the workflow run, in the history and in collections. The form offers this for a failed last step too, and only to the job's owner.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the prepared issue and #19918, which have the same cause</li><li>Both are needed for a user to notice the fix: the run and the history now agree</li><li>A workflow that fails in its last step can be repaired in the form</li><li>Reviewed, tested and split into commits that can be read alone</li></ul> | <ul><li>1059 added lines for a release branch, though 70% are tests</li><li>Changes the history for every rerun with the option, not only in workflows</li><li>Conflicts when merged forward, in code and tests</li><li>Two small gaps for mapped-over jobs</li></ul> |

<details><summary>Merging forward</summary>

Checked with a trial merge of each branch, as of 2027-01-01:

- **26.1:** two conflicts, in `ContentItem.vue` and `model/__init__.py`. The old remap function is the same there as in 26.0.
- **26.2 and `dev`:** also in `ToolForm.vue`, `history.utilities.js`, `tools/actions/__init__.py` and four test files (`dev` adds `navigation.yml`).
- **Two changes must be carried into `rerun.py` by hand,** because the old function is gone: 🔀 #25106 (26.2) also updates `tool_state` of waiting jobs, and 🔀 #25085 (`dev`) doesn't copy some actions of the failed job.
- 🔀 #25632, an open draft for 26.2, changes the check that both jobs use the same tool, which is now in `_get_job_to_replace`.

Every scope that has the new module has this cost. The PR should mention it.

</details>

## Narrower: the original scope

Only the link and the fixes around it, without the history and the form. Kept as [an alt branch](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>No client changes</li><li>Nothing changes for reruns outside workflows, apart from the fixes</li></ul> | <ul><li>The run turns green while the history shows neither output</li><li>A failed last step can't be repaired in the form</li><li>#19918 stays open, and its fix would change the same function again</li></ul> |

**Out.** It's the fallback if reviewers don't want the history change in 26.0.

## Narrower: without the history panel change

Drop `f62e22399ce`, the client's choice between items with the same number.

| Pros | Cons |
| --- | --- |
| <ul><li>That code runs for every history, also where nothing was rerun</li><li>One conflict less when merging forward</li></ul> | <ul><li>An open history keeps the failed dataset on top. The browser test found this</li><li>Without it, the new dataset would need its own number, which #19918 asks to avoid</li></ul> |

**Out.** The rest of the history fix depends on it.

## Narrower: without replacing whole collections

Drop `c0ea132f352`, so that a collection only gets its failed elements replaced one by one.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the comparison of two collections, the subtlest code of the branch</li></ul> | <ul><li>A step could be green with failed elements in its collection: the prepared issue again, for collections</li><li>Elements that a rerun discovers would be lost</li></ul> |

**Out.**

## Expand: the two gaps for mapped-over jobs – in

See [What goes in](#what-goes-in).

| Pros | Cons |
| --- | --- |
| <ul><li>Both are in functions the branch wrote or changed</li><li>Item 1 replaces a special case with one rule</li><li>The review of the expansion found both, and Codex one of them</li><li>The PR can then say that a rerun's outputs are always shown or in a collection</li></ul> | <ul><li>Both are rare, and older than the branch</li><li>Another round of tests after the branch was reviewed</li></ul> |

## Expand: a second rerun brings back an output that the first left out – out

If the first rerun is set to leave out an output, the run keeps the failed dataset for it. A second rerun that makes the output can't replace it, because the first rerun didn't have it (found by Codex).

| Pros | Cons |
| --- | --- |
| <ul><li>The waiting jobs could be resumed</li></ul> | <ul><li>Needs a record of which job a rerun replaced: a new column</li><li>Takes two reruns with different settings</li></ul> |

## Expand: resume jobs that wait for discovered elements – out

If the failed job found its collection elements itself, jobs waiting for single elements stay paused after the rerun.

| Pros | Cons |
| --- | --- |
| <ul><li>"Resume dependencies" can be offered here, and then resumes nothing</li></ul> | <ul><li>The new elements exist only once the rerun is done, so it needs a second remap at that point</li><li>The rerun can find other elements, and mapped-over steps have a fixed set of jobs</li></ul> |

The PR should name this limit.

## Expand: one rule for who owns a job – out

`JobManager` also counts jobs that a user started before logging in, `Job.is_owned_by` doesn't.

| Pros | Cons |
| --- | --- |
| <ul><li>One rule instead of two</li><li>Such users could use the option</li></ul> | <ul><li>Allows more than before, which deserves its own review</li><li>The form and the server already agree with each other</li></ul> |

## Expand: related features – out

| Feature | Why not here |
| --- | --- |
| Link the failed job and its rerun, to show failed attempts in the run | New column and new display. 🔀 #24786 does the same for whole runs, on `dev` |
| Rerun all failed jobs of a step (🎯 #18442) | A feature of its own, which could build on this module |
| The option for jobs with failed metadata (🎯 #8927) | Changes which jobs count as failed |
| Update the job counts stored when a run completed, or continue a failed run | The run's page counts live. Continuing means scheduling again |
| Repair older runs | Nothing recorded which job was a rerun of which |

## Left out on purpose

The name, tags and datatype that a mapped-over step sets are lost on a rerun of one of its jobs. It's an older gap and gets its own branch.

## Questions for John

1. **Is the history change fine for 26.0?** It affects every rerun with the option, and which of several items with the same number is on top. Recommended: yes. The alt branch is the fallback.
2. **The run no longer shows that a job failed first.** Fine, as for mapped-over steps today (recommended)?
3. **Should a rerun that can't take the failed job's place be refused** (as implemented, recommended), or run anyway with only a log entry, as before? It's its own commit.
4. **Is the new label right?** "Replace the failed job in the workflow run?"
