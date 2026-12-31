# Component - Interactive Tools

Cover how a running Interactive Tool gets from a job to a browser tab:

- Server: `InteractiveToolEntryPoint`, `InteractiveToolManager` (create, configure, `target_if_active`, stop, access checks), the runner hook that calls `configure_entry_points`, the `/api/entry_points` endpoints, and the proxy map that `gx-it-proxy` reads, including path-based versus subdomain targets.
- Client: `entryPointStore` (SSE versus 10 s polling, who starts watching) and `interactiveToolsStore`; every surface that reads them: the Activity Bar item and Interactive Tools panel, the `/interactivetool_entry_points/list` page, `InteractiveToolFrame`, the tool run page's `ToolEntryPoints`, the history item's open and stop buttons, the command palette and the dataset view's Explore tab.
- Tests: what exists at each level (unit, `test/integration`, `test/integration_selenium`, Vitest), which need Docker, and how to stub an active entry point without it.

Leave out container configuration and volumes (`tool_containers_volumes_and_enforcement.md`), the SSE pipeline itself (`sse_live_updates.md`) and Pulsar-specific port routing beyond naming the hook.

## Why

`selenium_interactive_tool_tests` adds browser coverage across these surfaces, and no note in `vault/research/` describes Interactive Tools beyond passing mentions in the dataset display and CORS notes. A store bug here (#24445) was found only by driving the UI, so later fixes will come back to this code.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_interactive_tool_tests/: needed the entry point lifecycle and the list of UI surfaces to plan coverage and its expansion.
