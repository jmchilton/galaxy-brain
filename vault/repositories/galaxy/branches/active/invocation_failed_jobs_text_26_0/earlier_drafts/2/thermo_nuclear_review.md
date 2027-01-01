Run via Opus 5.6 at low effort.

# Code quality review

Reviewed `b567318b3f8`; the fix is in `3d06bdd47be`. No structural problems, and one change.

**Changed**

- **The Debug tab now handles subworkflow steps on their own, before the tool steps.** They used to go through the tool steps' lookup first, which matches steps by position. If a run was cancelled before a subworkflow step was scheduled, that step could be listed as failed because a later tool step had failed. I found this by reading the code and have no test for it. In that case the tab still doesn't list the tool step that did fail, because the position lookup for tool steps predates the branch.

**Left alone**

- **`failedSubworkflowStep.ts` stays a separate file.** It has one caller, so I tried moving it into the component. That changes an import line that 26.2 also changed, and the merge then conflicts.
- **The listed subworkflow's state is set in the Debug tab, not in `useInvocationGraph`.** The composable would be the better place, and would fix "queued" in the graph and the Steps tab too. That's #23226, and too much for a release fix.
- **Tool steps are still matched by position,** as the [Codex review](codex_review.md) settled. `dev` already matches them by `order_index`.

**Checks on `3d06bdd47be`:** both E2E tests, the 29 unit tests in the directory, the type check and lint pass. It merges into 26.1 and 26.2 without conflicts; I ran no tests on the merged code.
