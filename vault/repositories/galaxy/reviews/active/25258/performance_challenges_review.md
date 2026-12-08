Profile: gx_performance_challenger (`_shared/reviewers/gx_performance_challenger.md`) · Model: Claude Opus 5.5 · Effort: medium · Reviewed commit: c44f6e8617d396251937d5656636d24ba48cec43

One finding; the rest of the change adds no meaningful load.

### P2 1: Submitting while the import runs leaves the tab polling the fetch job until it is reloaded

`useJobWatcher` (`client/src/composables/fetch.ts`) never disposes its `useResourceWatcher`. Submitting the run form unmounts the wizard, which also removes the `watch(job)` that would stop polling. The timer survives, so the tab requests `/api/jobs/{id}?full=true` every 3 seconds (10 in the background), even after the job finishes. Each abandoned import adds another poller.

The leak predates this PR, but leaving mid-import is now the intended path. Each response also carries the job's `params.request_json`, so it grows with the sample sheet.

**Evidence:** a throwaway vitest mounted `useFetchJobMonitor` and counted job requests over 60 fake seconds per phase:

| Phase | PR | With fix |
|---|---|---|
| mounted, job running | 20 | 20 |
| unmounted, job running | 20 | 0 |
| unmounted, job `ok` | 20 | 0 |

**Suggested fix:**

```diff
-    const { startWatchingResourceIfNeeded, stopWatchingResourceIfNeeded } = useResourceWatcher(jobResourceHandler);
+    const { startWatchingResourceIfNeeded, stopWatchingResourceIfNeeded, dispose } =
+        useResourceWatcher(jobResourceHandler);
+    onScopeDispose(dispose);
```

Import `onScopeDispose` from `vue`. Add a case to `SampleSheetWizard.test.ts`: import with a running job, unmount, advance the timers, and expect no further job requests.
