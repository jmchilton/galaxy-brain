# Debrief

Recommendation: post, assigned to John. Prepared 2026-12-31 against `dev` `16190f537e1`.

## Reproduced

- In a browser, stop through the API: from [`raw.md`](raw.md), not rerun here.
- On the event stream, with [`probe_entry_point_events.py`](probe_entry_point_events.py) (throwaway, 2 tests, stubbed tools): stopping through the API and a simulated job end each sent `job_update` but no `entry_point_update`. Configuring did send it.

## What changed from the raw draft

- **The suggested fix changed.** Raw proposed sending the event from `remove_entry_point(s)`. The list selects by job state, and on a stop or a normal finish those run before the new state is committed. In the simulated job end the tool was still listed at that point, with `active: false`. The proposal uses `job_update` (#25003), which is sent after the commit.
- Reopening the panel also refreshes the list; raw said only a reload, reconnect or another tool would.
- Raw says the test waited 60 seconds. `GIE_SPAWN` is 30 seconds by default, so the proposal says "at least 30".

## Not verified

- Real containers, a failing job, and the Kubernetes "Starting" case: code reading only.
- `release_26.1` and `release_26.2`: same dispatch code, not run. They lack `job_update`, so a backport needs the server-side alternative.

## Left out of the proposal

- Anonymous users never get `entry_point_update` and don't poll with SSE on, though a comment in `configure_entry_points` says they fall back to polling. `job_update` reaches them, but only helps for tools already listed.
- Stopping one entry point of a tool with several removes only that one locally. The proposed fix would cover the rest.
- The dead workflow override raw mentions is already #23983.

## Review

One round. It corrected the job-failure ordering, marked the job-end row as not seen in a browser, and added the Kubernetes case. No duplicate or open fix was found.
