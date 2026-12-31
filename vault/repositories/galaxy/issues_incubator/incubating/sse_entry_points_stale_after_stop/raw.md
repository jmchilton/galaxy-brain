# With SSE updates on, a stopped interactive tool stays listed until reload

Found 2026-12-31 by `gx_workhorse` while expanding `selenium_interactive_tool_tests` (branch record: `vault/repositories/galaxy/branches/active/selenium_interactive_tool_tests/`). Seen on upstream `dev` at `16190f537e1`. Not security-relevant.

## What happens

- Galaxy runs with `interactivetools_enable: true` and `enable_sse_updates: true`.
- A user has two running interactive tools and the Interactive Tools activity panel open.
- One tool is stopped somewhere other than this page: `DELETE /api/entry_points/<id>` from a script or another tab.
- The panel keeps listing the stopped tool as Running, with its stop button and new-tab link. It waited 60 seconds in the test; nothing would remove it short of a reload, an SSE reconnect or another tool being configured.
- With `enable_sse_updates: false` the same steps drop the tool within the 10 second poll.

## Why (code reading, confirmed by a run)

- `client/src/stores/entryPointStore.ts` `startWatchingEntryPoints`: with `enable_sse_updates` the store fetches once, connects SSE and never polls; it refetches only on an `entry_point_update` event or an SSE reconnect.
- `lib/galaxy/managers/interactivetool.py`: the only call to `self.dispatcher.entry_point_update(...)` is in `configure_entry_points`. `stop`, `remove_entry_point` and `remove_entry_points` (the job-end path) send nothing, and neither does `create_entry_points`.
- So under SSE the client hears about a tool becoming active, and about nothing else.

## Likely also affected (code reading only, not run)

- A tool whose job ends on its own (container exits, job fails): `remove_entry_points` sends no event.
- A newly submitted tool does not show as "Starting" until its ports are configured, since creation sends no event. Mostly masked because the tool form's own success page fetches.
- The Activity Bar count, the list page (`/interactivetool_entry_points/list`) and the history item's stop button all read the same store, so they go stale the same way.

## Reproduction used

An integration Selenium test on the branch's stubs, not kept on the branch because it fails:

```python
class TestInteractiveToolsPanelSSESeleniumIntegration(BaseInteractiveToolsSeleniumIntegration):
    # handle_galaxy_config_kwds: enable_celery_tasks False, enable_sse_updates True

    @selenium_test
    def test_interactive_tools_panel_drops_tool_stopped_elsewhere(self):
        stopped, kept = (self._get_random_name(prefix="panel entry ") for _ in range(2))
        self._create_active_entry_point(name=stopped)
        self._create_active_entry_point(name=kept)
        self.home()
        self.interactive_tools_panel_open()
        self.interactive_tool_wait_running(stopped)
        self.interactive_tool_wait_running(kept)
        self._stop_entry_point(stopped)   # DELETE /api/entry_points/<id> as the browser's user
        self.interactive_tools_panel_active_tool(stopped).wait_for_absent(wait_type=self.wait_types.GIE_SPAWN)
```

Result under Playwright: timeout, the row still `data-state="running"`. The same test body in the polling class (`test_interactive_tools_panel_drops_tool_stopped_elsewhere` in `test/integration_selenium/test_interactive_tools_panel.py`) passes.

## Possible fix

Dispatch `entry_point_update` for the job's user from `remove_entry_point`/`remove_entry_points` (and probably `create_entry_points`), the same way `configure_entry_points` does. The failing test above could then join the SSE class on that branch's `InteractiveToolsPanelLiveUpdates` mixin.

## Related

- `enable_sse_updates` defaults to false, so default deployments poll and are unaffected.
- `.github/workflows/integration_selenium.yaml` sets `GALAXY_CONFIG_OVERRIDE_ENABLE_SSE_ENTRY_POINT_UPDATES`, an option that no longer exists in `lib/galaxy` (noted by brain research; code reading).
