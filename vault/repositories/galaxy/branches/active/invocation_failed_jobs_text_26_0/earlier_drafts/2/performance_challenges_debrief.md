Run via Opus 5.6 at low effort.

# Performance challenges

Nothing to fix. The branch adds no polling and no server code. Its only new cost is on the Debug tab, which asks for one `jobs_summary` per subworkflow step each time it opens.

- **Requests:** 10 subworkflow steps gave exactly 10 requests in a throwaway component test. The client's limiter allows 100 requests per 3 seconds, so only a very large workflow would come near it.
- **Size:** about 90 bytes per response. It holds counts per state, so it doesn't grow with the number of jobs.
- **Database:** 4 queries per subworkflow. Ten subworkflows with 20,000 jobs in all took 21 ms in total.
- **Over HTTP:** 10 requests, 6 at a time, took 0.3 s on the development server, and 50 took 0.7 s.
- **For comparison:** while an invocation runs, its page already sends two requests every 3 seconds, and each of those walks every subworkflow.

The database times are from SQLite in memory, not from PostgreSQL with millions of jobs. The queries look up steps and jobs by indexed IDs, so I expect no surprise there, but I didn't check a plan.

## Possible, not recommended

The requests could be skipped when only the workflow's own tool steps failed. `stepsJobsSummary` already includes the jobs inside subworkflows, so the page can tell that no failure is in one. In the test this took 10 requests to 0, and it stayed at 10 when a subworkflow had the failure. It adds about 20 lines to save a few small requests per click, so I'd leave it out unless a reviewer asks.

<details><summary>The change</summary>

In `client/src/components/WorkflowInvocationState/WorkflowInvocationFeedback.vue`, against the uncommitted version of 23:24 UTC. Type check, ESLint and Prettier pass. The request counts are from the same logic on `3b2b73e7159`, which also merged into that file on 26.1 and 26.2 without conflicts.

```diff
@@ -26,13 +26,32 @@
 
 const invocationStore = useInvocationStore();
 
-// `stepsJobsSummary` doesn't say which jobs a subworkflow step ran, so read them from the subworkflow's own invocation.
-// Its summary may already be in the store, but from when jobs were still running.
-for (const { subworkflow_invocation_id } of props.invocation.steps) {
-    if (subworkflow_invocation_id) {
-        invocationStore.fetchInvocationJobsSummaryForId({ id: subworkflow_invocation_id });
-    }
-}
+/** Whether a job inside a subworkflow failed: `stepsJobsSummary` has it, but no step here ran it */
+const subworkflowJobsFailed = computed(() =>
+    props.stepsJobsSummary.some(
+        (summary) =>
+            errorCount(summary) > 0 &&
+            !props.invocation.steps.some((step) =>
+                summary.model === "ImplicitCollectionJobs"
+                    ? step.implicit_collection_jobs_id === summary.id
+                    : step.job_id === summary.id,
+            ),
+    ),
+);
+
+// `stepsJobsSummary` doesn't say which subworkflow step ran a job, so read that from each subworkflow's own invocation,
+// one request each. Its summary may already be in the store, but from when jobs were still running.
+watch(
+    subworkflowJobsFailed,
+    (failed) => {
+        for (const { subworkflow_invocation_id } of failed ? props.invocation.steps : []) {
+            if (subworkflow_invocation_id) {
+                invocationStore.fetchInvocationJobsSummaryForId({ id: subworkflow_invocation_id });
+            }
+        }
+    },
+    { immediate: true },
+);
 
 const { workflow } = useWorkflowInstance(props.invocation.workflow_id);
 
@@ -88,7 +107,7 @@
 function subworkflowJobsSummary(stepId: number) {
     // Not every workflow step has an invocation step if the run was cancelled, so don't look it up by position
     const invocationStep = props.invocation.steps.find((step) => step.order_index === stepId);
-    const subworkflowInvocationId = invocationStep?.subworkflow_invocation_id;
+    const subworkflowInvocationId = subworkflowJobsFailed.value && invocationStep?.subworkflow_invocation_id;
     return subworkflowInvocationId ? invocationStore.getInvocationJobsSummaryById(subworkflowInvocationId) : null;
 }
 
```

</details>
