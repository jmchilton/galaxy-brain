# With SSE updates on, a stopped interactive tool stays listed as running

With `enable_sse_updates: true`, an interactive tool that ends, or is stopped from another tab or through the API, stays listed as "Running" in pages that are already open.

| What happens to the tool | Polling (default) | `enable_sse_updates: true` |
| --- | --- | --- |
| It becomes ready | ✅ within 10 seconds | ✅ right away (see details for Kubernetes) |
| Stopped in this tab | ✅ right away | ✅ right away |
| Stopped in another tab or through the API | ✅ within 10 seconds | ❌ still "Running" |
| Its job ends or fails | ✅ within 10 seconds | ❌ still "Running" |

Polling times are for a visible tab. The last row comes from the events Galaxy sends and from reading the code; the stop through the API was reproduced in a browser.

The user sees a tool that is gone, with a link that no longer works and a stop button with nothing to stop. The Interactive Tools panel, its count in the Activity Bar, the list of active tools and the stop button on the history item all use the same client data, so all of them are out of date.

The list only catches up when something else refreshes it: reloading the page, reopening the panel or the list of active tools, the event stream reconnecting, or another tool becoming ready.

**To reproduce**, with `interactivetools_enable` and `enable_sse_updates` both `true`:

1. Start an interactive tool, open the Interactive Tools panel and wait for the tool to be "Running".
2. Stop it from a second tab, or with `DELETE /api/entry_points/<id>`.
3. The panel in the first tab still lists it as "Running".

<details><summary>Why it happens</summary>

With SSE on, `entryPointStore.ts` doesn't poll. It refetches the list when it receives an `entry_point_update` event. The server sends that event only from `InteractiveToolManager.configure_entry_points`; stopping a tool or finishing its job doesn't send it.

</details>

<details><summary>What was checked, and on which version</summary>

All on `dev` at `16190f537e1`:

- **Stopped through the API, in the browser:** a Selenium test with two running tools waited at least 30 seconds, three polls' worth, and the stopped one was still "Running". The same test passes with polling.
- **Events on `/api/events/stream`:** configuring a tool sent `entry_point_update`. Stopping it through the API sent only `job_update`. So did a simulated job end, which removed the entry points and then set the job to `ok`, as Galaxy does when a job finishes. `GET /api/entry_points?running=true` no longer listed the tool after either.
- **A failing job** wasn't run. From the code, it doesn't send `entry_point_update` either.
- The tools were database records with a stubbed port, not real containers.
- The Activity Bar count, list page and history item weren't tested; they read the same store.
- `release_26.1` and `release_26.2` also send the event only from `configure_entry_points`. They weren't run.

</details>

## Context

Bug discovered while working on 🌿[selenium_interactive_tool_tests](https://github.com/jmchilton/galaxy/tree/selenium_interactive_tool_tests), which adds browser tests for the Interactive Tools panel. A follow-up to 🔀 #22513, which added the SSE updates, and 🔀 #25003, which added the `job_update` event used below.

## Proposed Approach

Have the client also refetch the list when a `job_update` event reports a change to the job of a tool it lists. Galaxy already sends that event when a tool is stopped and when its job ends, after the new job state is committed.

<details><summary>Details</summary>

- Add `job_update` to the event types in `useNotificationSSE.ts` and listen for it in `entryPointStore.ts`. Refetch only if one of the event's jobs has an entry in the store, or if the event is a `resync`, so other jobs don't cause requests.
- Add store unit tests for a listed job, an unlisted job and a `resync`, and a browser test that stops a tool through the API with SSE on.
- `job_update` is only on `dev`. A fix for 26.1 or 26.2 would need the first alternative below.
- From the code, this should also fix a tool on the Kubernetes runner staying "Starting". That runner configures the ports, and so sends `entry_point_update`, before the job is running.
- A newly created tool also sends no `entry_point_update`, so other tabs may not show it as "Starting". That is a smaller gap and could be handled separately.

</details>

## Alternative Approaches

The server could send `entry_point_update` in the missing cases, or the client could keep polling slowly with SSE on. We prefer `job_update` because it is already sent at the right moment.

<details><summary>Alternatives In Detail</summary>

### Alternative: Send `entry_point_update` when a tool is stopped or its job ends

<details><summary>Description</summary>

#### Details

The obvious place is `remove_entry_point` and `remove_entry_points`, but that is too early. `GET /api/entry_points?running=true` selects by job state. When a tool is stopped or its job finishes, the entry points are removed before the job's new state is committed. A client that refetched then could still be sent the tool, now shown as "Starting", and wouldn't hear about it again. (`JobWrapper.fail` commits the state first, so it doesn't have this problem.) The event would have to be sent after the job state is committed, in `stop` and at the end of `JobWrapper.finish`, as well as when a job fails or is deleted.

#### Why the proposed approach is preferred

It needs a new event at each place a tool's job can end, while `job_update` already covers them. This alternative is the better fit for the release branches, which don't have `job_update`.

</details>

### Alternative: Keep a slow poll with SSE on

<details><summary>Description</summary>

#### Details

The client would refetch every minute or so as well as on events.

#### Why the proposed approach is preferred

The list would still be wrong for up to a minute, and replacing this polling is the purpose of `enable_sse_updates`.

</details>

</details>
