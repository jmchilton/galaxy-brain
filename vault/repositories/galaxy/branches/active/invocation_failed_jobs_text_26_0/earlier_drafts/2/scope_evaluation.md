# Scope evaluation

**Recommendation: one more modest expansion. Make the invocation page find each step's jobs by the step's `order_index`, not by its place in the list.** The API leaves out steps that never started, so every step after a missing one shows another step's jobs. The **Debug** tab can then name a step that never ran as the failed one, and leave out the one that did fail. The branch already fixes this for subworkflow steps in the Debug tab. Do the same for the seven lookups listed below, in six client files, and add one E2E test. `dev` already has this fix (`b56b84bbbd3` and `9ff065438d4`). The cost is one small merge conflict with 26.2, in `WorkflowInvocationFeedback.vue`, where the branch now merges cleanly.

Run via Opus 5.6 at low effort.

The wrong steps come from reading the code; I haven't reproduced them. The merge results are from trial merges. I didn't type-check the edits.

It takes a "run after" connection (one without data) to a step that hasn't finished: the scheduler records no step until then. If the first step fails, the waiting step is never recorded, so no cancelling is needed. That's uncommon, which is the best argument for stopping here instead. [As implemented](#as-implemented) is a sound result if you want to keep the clean merge.

<details><summary>What to build</summary>

Replace `steps[x]` with `steps.find((step) => step.order_index === x)`. Paths are under `client/src/`:

| File | Lookup | Effect |
| --- | --- | --- |
| `components/WorkflowInvocationState/WorkflowInvocationFeedback.vue` | `steps[Number(index)]` | Tool steps the Debug tab lists |
| `components/WorkflowInvocationState/WorkflowInvocationStep.vue` | `steps[props.workflowStep.id]` | Details when a step is expanded, including the subworkflow steps this branch lists |
| `composables/useInvocationGraph.ts` | `steps[i]` | State and color in the graph, Steps tab and Debug tab |
| `components/Workflow/Invocation/Graph/InvocationGraph.vue` | `steps[activeNodeId]` | Header of the step selected in the graph |
| `components/WorkflowInvocationState/WorkflowInvocationError.vue` | `steps[dependentWorkflowStep.value.id]` | The step a failure message points to |
| `composables/useInvocationMessageStepData.ts` | `steps[orderIndex]`, `steps[finalStepIndex]` | Same, inside subworkflows |

- **Leave alone:** `steps[stepInput.source_step]` in the template of `WorkflowInvocationStep.vue`. It only labels the inputs of an unscheduled subworkflow, and changing it conflicts with 26.1 and 26.2.
- **Merges:** 26.1 is clean. In 26.2, only the Feedback lookup conflicts, because the next line changed there: keep 26.2's lines and change the lookup. On `dev`, two more files conflict (`InvocationGraph.vue`, `useInvocationGraph.ts`). Keep `dev`'s lookups.
- **Still by position on 26.1 and 26.2:** the step search in `WorkflowInvocationSteps.vue`, which 26.0 doesn't have.
- **Commit:** its own, after the Debug tab change.
- **E2E test:** next to `test_debug_tab_lists_subworkflow_with_failed_job`, with these steps after the input:
  1. a failing `exit_code_from_file`
  2. a `cat` that runs after step 1, with `$step: <step 1>` under `in`
  3. another failing `exit_code_from_file`, fed by the input

  The Debug tab should list the first and third. From the code, it now lists the first and second.
- **No unit test in `useInvocationGraph.test.ts`:** 26.1 and 26.2 have that file and 26.0 doesn't, so adding it would conflict.

</details>

## Possible Decompositions

The branch adds 192 lines. It could split into these PRs, in any order:

1. **Progress text:** the move into a function, the baseline tests and the new wording.
2. **Debug tab:** subworkflow steps, "failed or deleted", and their E2E test. It uses `failedCount` from 1, so if it lands first it has to bring that along.
3. **Step lookup**, if added: a backport from `dev` that stands on its own.

## Scopes considered

### As implemented

The jobs bar names failed and deleted jobs, and the Debug tab lists subworkflow steps that have them.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers the issue and the run in its screenshot</li><li>Reviewed and tested</li><li>Merges cleanly into 26.1 and 26.2</li></ul> | <ul><li>After a missing step, the Debug tab finds subworkflow steps correctly but not tool steps</li><li>A subworkflow step listed there can expand to another step's details</li></ul> |

### Find every step by `order_index` (recommended)

As described at the top. The Codex and code quality reviews both raised it and left it, because it predates the branch.

| Pros | Cons |
| --- | --- |
| <ul><li>The page stops blaming the wrong step</li><li>Finishes a fix the branch started</li><li>One-line edits, already accepted on `dev`</li></ul> | <ul><li>Needs a "run after" connection to show</li><li>One conflict with 26.2, two more files on `dev`</li><li>Touches five files the branch otherwise doesn't</li></ul> |

### Only the lookups that merge cleanly

The same, without the one in `WorkflowInvocationFeedback.vue`.

| Pros | Cons |
| --- | --- |
| <ul><li>Merges cleanly into 26.1 and 26.2</li></ul> | <ul><li>Leaves out the lookup that names the wrong failed step</li></ul> |

### Show failed subworkflows in the graph and Steps tab (#23226)

They say "queued" there, while the Debug tab now says "failed". Both the re-scope and code quality reviews raised it.

| Pros | Cons |
| --- | --- |
| <ul><li>All tabs would agree</li><li>`failedSubworkflowStep.ts` could go</li></ul> | <ul><li>Successful subworkflows say "queued" too, so it needs every state, updated during the run</li><li>An open feature request, assigned to ahmedhamidawan</li><li>`useInvocationGraph.ts` differs by about 200 lines in 26.2</li></ul> |

### Count jobs of a mapped step that was cancelled while creating them

Codex found that the server leaves these out, so the bar can say "0 of 0 jobs".

| Pros | Cons |
| --- | --- |
| <ul><li>The bar's counts would be right after such a cancel</li></ul> | <ul><li>A server change to counts other pages use</li><li>Not reproduced</li><li>About cancelled runs, not failed ones</li></ul> |

### Refresh the bar after a failed job is rerun

From the re-scope review: after a rerun in a subworkflow, the bar can still say "1 failed" until the page is reloaded.

| Pros | Cons |
| --- | --- |
| <ul><li>The bar and Debug tab would agree</li></ul> | <ul><li>Needs a rule for when a finished run is fetched again</li><li>A reload fixes it</li></ul> |

### Skip the Debug tab's requests when no subworkflow failed

From the performance review, which has the code.

| Pros | Cons |
| --- | --- |
| <ul><li>No extra requests if only tool steps failed</li></ul> | <ul><li>About 20 lines to save a few small requests</li></ul> |

### Narrower: only the progress text

The branch before its first expansion, kept in [`alts/original_scope.md`](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest fix for the issue as written</li></ul> | <ul><li>For a failure in a subworkflow, the page says jobs failed but not where</li></ul> |

The [first evaluation](earlier_drafts/1/scope_evaluation.md) also ruled out progress text for each subworkflow, a separate bar color for deleted jobs, a tooltip, and corrected job state lists. Nothing since changes that. Paused jobs are tracked separately and aren't counted here.
