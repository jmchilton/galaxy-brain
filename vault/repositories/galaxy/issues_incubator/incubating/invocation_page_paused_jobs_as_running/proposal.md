# Invocation page has no Debug tab when a failed job leaves later jobs paused

When a job in a workflow fails and the jobs that need its output are paused, the invocation page treats the run as still going, so the **Debug** tab for finding out what failed never appears.

Two runs on `dev` (83f14d24a3d), both with a failed job and both marked `completed` by the server:

| Nothing depends on the failed job | A later job depends on it and is paused |
| --- | --- |
| ![Invocation page with the tabs Overview, Steps, Inputs, Outputs, Report, Export, Metrics and Debug, and no Cancel button](https://raw.githubusercontent.com/jmchilton/galaxy-brain/main/vault/repositories/galaxy/issues_incubator/incubating/invocation_page_paused_jobs_as_running/without_paused_jobs.png) | ![Invocation page without a Debug tab, with Report and Export grayed out, a spinner and a Cancel Workflow button](https://raw.githubusercontent.com/jmchilton/galaxy-brain/main/vault/repositories/galaxy/issues_incubator/incubating/invocation_page_paused_jobs_as_running/paused_run.png) |
| ✅ **Debug** tab | ❌ no **Debug** tab |
| ✅ **Report** and **Export** work | ❌ **Report** and **Export** are disabled |
| ✅ The page stops asking for updates | ❌ The page asks for the job states about every 3 seconds for as long as it's open |

The tooltip on the disabled tabs starts with "This workflow is not currently scheduled. The current state is completed."

A failure in the middle of a workflow usually pauses what comes after it, so the tab is missing in the runs that need it most. The page stays like this until the user does something, such as rerunning the failed job or cancelling the run.

<details><summary>Steps to reproduce</summary>

Run this workflow with Galaxy's test tools and any text dataset, then open the invocation:

```yaml
class: GalaxyWorkflow
inputs:
  text_input: data
steps:
  works:
    tool_id: cat
    in: {input1: text_input}
  fails:
    tool_id: job_properties
    state: {thebool: true, failbool: true}
  waits:
    tool_id: cat
    in: {input1: fails/out_file1}
```

Without the last step, the **Debug** tab is there.

</details>

<details><summary>Failing unit test</summary>

On `dev`, with this added to `WorkflowInvocationState.test.ts`, the `expect` fails:

```ts
it("shows the Debug tab for a completed invocation with failed and paused jobs", async () => {
    const id = "paused-jobs";
    invocationById[id] = { ...invocationData, id, state: "completed" };
    invocationJobsSummaryById[id] = { ...invocationDataJobsSummary, states: { ok: 1, error: 1, paused: 1 } };
    const wrapper = await mountWorkflowInvocationState(id, true, true);
    expect(wrapper.find(selectors.invocationDebugTab).exists()).toBe(true);
});
```

</details>

<details><summary>Cause</summary>

The client and the server disagree about paused jobs:

- **Client:** `paused` is in `NON_TERMINAL_STATES` in `client/src/api/jobs.ts`. `isTerminal()` in `WorkflowInvocationState/util.ts` uses that list, and the **Debug**, **Report** and **Export** tabs, the Cancel button and the polling all depend on it.
- **Server:** `paused` is in `Job.settled_states`, the states a job won't leave without outside action, so the invocation becomes `completed`.

The page doesn't agree with itself either: `WorkflowInvocationStep.vue`, used in the **Steps** tab, has its own list of finished states, which includes `paused`.

</details>

## Context

Partly a regression in 25.1, where 🔀 #19305 added `paused` to `NON_TERMINAL_STATES`: in 25.0, **Report** and **Export** were enabled for these runs. The **Debug** tab, 🔀 #20624, was new in 25.1, so it has never appeared for them. The server has marked these runs as `completed` since 🔀 #21532, in 26.0. Related to 🎯 #21332, which also reports that paused jobs look like running ones in the progress bar.

## Proposed Approach

On the invocation page, treat a run as settled when its remaining jobs are all paused, as the server does. Show **Debug** if a job failed and enable **Report** and **Export**. Keep the Cancel button while jobs are paused, and keep following the run, but less often.

<details><summary>Approach details</summary>

- Add a "settled" check for the invocation page beside `isTerminal()`, and leave `NON_TERMINAL_STATES` alone. The admin jobs list, the stop button of a job and the code that waits for a job use it too.
- **Cancel** still does something here: it deletes the paused jobs. In a test on `dev`, the run became `cancelled` and the **Debug** tab appeared.
- **Polling** is how the page notices that the user reran the failed job. In a test on `dev`, the open page updated by itself after a rerun, once the job that had been paused finished. If polling stopped, the page would show the old state until a reload.
- A run with paused jobs and no failed ones, for example over quota, would still have no **Debug** tab.

</details>

## Alternative Approaches

Taking `paused` out of `NON_TERMINAL_STATES` is smaller, but changes other pages and makes the invocation page stop following a run that the user resumes.

<details><summary>Alternatives In Detail</summary>

### Alternative: Remove `paused` from `NON_TERMINAL_STATES`

<details><summary>Description</summary>

#### Details

One word in `client/src/api/jobs.ts`. It brings back how 25.0 treated paused jobs, on the invocation page and everywhere else that uses the list.

#### Why the proposed approach is preferred

Users could no longer stop a paused job from its page, the admin jobs list would no longer count paused jobs as unfinished, so admins couldn't stop them there, and code that waits for a job would take a paused one as finished. The invocation page would also lose the Cancel button and stop updating.

</details>

### Alternative: Show **Debug** as soon as any job has failed

<details><summary>Description</summary>

#### Details

Show the tab while other jobs still run, without looking at paused jobs at all.

#### Why the proposed approach is preferred

Users would see failures sooner, but it changes what the page does on purpose: a unit test checks that the tab is absent while a job runs. It also leaves **Report** and **Export** disabled.

</details>

</details>
