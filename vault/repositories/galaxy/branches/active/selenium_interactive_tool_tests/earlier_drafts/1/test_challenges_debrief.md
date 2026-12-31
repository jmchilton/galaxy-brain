Run via claude-fable-5-2 at low effort.

# Test challenges debrief

The branch adds no unit tests, so the challenge was about its two integration Selenium tests and their helpers. I strengthened the first test's two weakest assertions and added two helpers to the shared base class. The commit structure is unchanged (four commits); the new head is `787af102052`, not pushed.

## Changes made

- **Stop is checked through the API, not the database.** The test used to load the `InteractiveToolEntryPoint` from the app's SQLAlchemy session and assert `deleted`. The entry points API does not filter on `deleted`; it filters on the job's state. The test now asserts that the tool's name is gone from `GET /api/entry_points?running=true` for the browser's user, which is what the client's next refresh reads. That fails if the stop marks the entry point deleted but leaves the job running, in which case the tool would reappear in the panel.
- **The new tab link is checked for where it goes.** The test only waited for the link to be visible. It now asserts that the `href` host starts with the entry point's id, so a link to the wrong tool or to Galaxy's own display route fails. I compare the id and not the whole URL because the browser and the API client can reach Galaxy under different host names (as they do behind the local Vite proxy).
- **`_running_entry_points()`** on the base class: the browser user's entry points from the API, keyed by name. Used twice by the first test.
- **`_create_active_entry_point(name)`** on the base class: create the stub job and configure its entry point in one call. The create-then-configure pair was repeated three times across the two tests.

Commits after the rebase:

| Commit | Content |
|---|---|
| `f68fc48f8c4` | Shared stubs, now with the two helpers above |
| `4d6fa7ca7b0` | Selectors and panel helpers (unchanged) |
| `94e56405592` | `test_interactive_tools_panel_running_and_stop` |
| `787af102052` | `test_interactive_tools_panel_shows_second_tool` |

## Checks

- Both panel tests under Playwright with the run script: 2 passed.
- ruff, black and isort on the two changed files: clean.
- `test_entry_point_sse.py` was not rerun; its base class only gained two methods it does not call.
- No Selenium pass, as instructed.

## Challenged and left alone

- **"Running" is asserted on `data-state`, an attribute this branch adds.** It is bound to the same `tool.active` flag as the visible "Running" text, and the extraction rules prefer attributes over text.
- **The first test never sees "Starting...".** The entry point is configured before the page loads. Observing the transition is a separate behavior (the watcher refreshing an existing entry) and is listed below.
- **The second-tool test.** It fails at its own wait for the second tool without `4c8e88243a7` (the coordinator's red check), and its last line confirms the first tool survived the list update. Nothing to change.
- **Tests reach into the app to create the job and entry point.** No API can create an entry point without a real container runtime, so the stub is the only option on CI. It predates the branch in `test_entry_point_sse.py`.
- **The SSE test still does create and configure as two steps.** It takes its SSE baseline in between, so `_create_active_entry_point` doesn't fit.

## Fail-without reasoning

- `test_interactive_tools_panel_running_and_stop` covers behavior already on `dev`, so it is effectively a baseline test. It would fail at `interactive_tool_wait_running` if the panel stopped listing active entry points, at the `href` assertion if the link pointed elsewhere, at `wait_for_absent` if the stop button or the DELETE broke, and at the API assertion if the server kept the job running.
- `test_interactive_tools_panel_shows_second_tool` fails at the wait for the second tool with the store fix reverted.

## Missing coverage I would add

These are all new tests, so I left them for the scope expansion.

1. **Starting to Running.** Create an unconfigured entry point, see it listed as starting with no new tab link, configure it, and see it turn Running without a reload. Needs a `starting` selector.
2. **Second tool under SSE.** The current test runs with polling only. A variant with `enable_sse_updates` covers the push path that `test_entry_point_sse.py` checks only by timestamp.
3. **A tool that ends elsewhere disappears.** Stop the entry point through the API or mark the job finished, and check the panel drops it on the next refresh. `updateEntryPoints` has separate logic for removals.
4. **Opening a tool from its name.** Clicking the name routes to `/interactivetool_entry_points/<id>/display`; assert the route and that the frame points at the tool's target.
5. **The entry points list page** (`/interactivetool_entry_points/list`): the tool is listed and can be stopped from there.
6. **The panel's launch list and search.** Tools with `tool_type: interactive` are listed, the search box filters them, "No matching interactive tools found" shows on no match, and clicking one opens its tool form. This needs an interactive tool in the test tool panel.
7. **A failed stop.** The store records an error message and rethrows; nothing in the panel shows it. Worth checking what the user sees before writing a test, since it may be a product gap.
8. **Another user's tools are not listed.** Cheap with the stubs: create an entry point for a second user and assert it is absent once the first user's own tool is Running.
