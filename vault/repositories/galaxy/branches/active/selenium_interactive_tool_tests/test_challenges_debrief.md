Run via claude-fable-5-2 at low effort.

# Test challenges debrief

The branch adds no unit or API tests, so the challenge covered its 13 integration Selenium tests (16 collected with the SSE reruns and `test_entry_point_sse.py`) and their helpers. Every test fails without the behavior it covers. I strengthened four of them; nothing was dropped. The commit structure is unchanged (15 commits, one test per commit); the new head is `43087950c93`, not pushed.

## Changes made

- **`test_interactive_tools_panel_drops_tool_stopped_elsewhere`** (`fcc63ec775a`). It marked the page as soon as both tools showed, without waiting for the launch list. The panel fetches the active tools once more after its launch list loads, so that request could have delivered the removal in place of the poll. The test now uses `_expect_live_update()` and `_assert_live_update()`, as the two mixin tests do.
- **`test_interactive_tool_opens_from_panel`** (`0f7b01bcfce`). The frame's address was only compared with the panel's new tab link, and both come from the same field. It now also asserts that the frame's host starts with the entry point's id.
- **`test_interactive_tools_list_running_and_stop`** (`cf1af5d25a0`). The last check, that the side panel no longer lists the tool, could pass without the panel ever having listed it. The test now waits for the panel to show the tool as Running before stopping it.
- **`test_interactive_tool_display_of_stopped_tool`** (`ce8ab4af0e0`). The alert it waited for also reports a failed request for the active tools ("Failed to load interactive tool: ..."). The test now asserts the alert's text contains "not found".

The four fixups were squashed into their commits; the two that touched the end of the panel file at their commit needed a manual conflict resolution. `git diff ef66015b8fd 43087950c93` is seven added and four removed lines in the two test files.

## Checks

| Check | Result |
|---|---|
| The four changed tests, Playwright | 4 passed |
| Red check: polling off (`startWatchingResource()` commented out in `entryPointStore.ts`), `shows_second_tool` and `drops_tool_stopped_elsewhere` in the polling class | 2 failed, each at its wait for the change; client file restored |
| ruff on the three test files at every commit; black and isort on the final tree | clean |

No Selenium pass, as instructed. The other twelve collected tests were not rerun; their code is unchanged.

## Would each test fail without what it covers?

By reasoning against the client code, except the two red-checked ones.

| Test | Fails when |
|---|---|
| `panel_running_and_stop` | the stop button does nothing (entry stays), stops only locally (API still lists it), or the new tab link points elsewhere |
| `panel_shows_second_tool` (polling, SSE) | no poll or push reaches the open panel (red-checked for polling); under SSE also when no event is pushed |
| `panel_starting_then_running` (polling, SSE) | a Starting tool has a new tab link, or the panel never moves to Running |
| `panel_drops_tool_stopped_elsewhere` | the poll does not remove entries (red-checked) |
| `activity_counts_tools` | the count ignores Starting tools, does not follow the poll, or does not drop after a stop |
| `opens_from_panel` | the name link does not route to the display page, or the frame loads another address |
| `panel_launch_list` | the launch list omits a tool, the search does not filter, or a click does not open the tool form |
| `list_running_and_stop` | the status, link or stop on the list page breaks, or the stop is local only |
| `list_search` | the filter does not narrow rows or does not show the no-match message |
| `display_of_stopped_tool` | the page shows a frame or the "no URL" alert for a tool that is gone |
| `history_item_stops_interactive_tool` | the history item's stop button is missing, does nothing, or Delete does not return |
| `history_item_display_opens_interactive_tool` | View shows the dataset in place of opening the tool (no `window.open`), or opens another tool |

## Challenged and left alone

- **The mount fetch can still race the change in the three live update tests.** `_expect_live_update()` waits until that request has gone out, not until it has returned. If its response carried the change, a polling-class test would pass without a poll. This weakens the test in a narrow window and cannot make it fail; the SSE class asserts the pushed event separately. Closing it needs a wait on network idle, which the driver abstraction does not offer.
- **The SSE timestamp advances on any event type.** A `history_update` in the window would satisfy `_wait_for_sse_event_after`. Nothing in the two tests changes a history after the baseline, and the hook is the product's own.
- **`interactive_tools_activity_wait_for_count(0)` at the start of the count test** passes before the first fetch returns. It is a precondition for a fresh user, and the later counts are exact.
- **`self._running_entry_points()[name]["id"]` appears six times.** A one-line `_running_entry_point_id(name)` helper would read slightly better; not worth rewriting six commits.
- **"Running" and "Starting" are asserted by text once each** in the panel tests, next to the attribute-based waits. They check the visible label, which the inert attribute does not prove.
- **`_mark_page()` / `_assert_page_not_reloaded()`** guard against a helper that refreshes the page; nothing in the tests does today. Cheap, kept.
- **API helper use.** `GET entry_points?running=true` and `DELETE entry_points/{id}` each sit in one base-class helper. The stubs write to the database because no API creates an entry point without a container runtime.
- **`writing_tests.md` and the E2E guides.** Setup goes through the database stubs and the API, selectors are in `navigation.yml`, reusable operations are in `NavigatesGalaxy` with a component prefix, names are random, and the history tests use `@managed_history`. No sleeps.

## Flakiness by construction

Nothing found. Polling waits use `GIE_SPAWN` (30 s) against the 10 s poll. Each test registers a fresh user, so counts and the empty list are exact. `assert_absent` is only used on elements replaced in the same render as the element just waited for. The entry point stop API commits before it returns, so the API checks after a UI stop do not race.

## Missing coverage worth adding

Not added, per the task; in rough order of value.

1. **A Starting tool on the list page.** Status "Starting", no new tab link, then Running after configuration. The panel has this test; the list page does not. Needs a `list.starting` selector.
2. **The display page of a Starting tool.** It shows the danger alert "No URL available for this interactive tool." and, from code reading, never moves to the frame's Running state on its own unless the store updates. Decide the expected behavior first; it may be a product issue.
3. **A tool stopped while its display page is open.** The frame's entry point is a computed over the store, so the page falls to the "no URL" alert and not to "not found".
4. **A job with two entry points** (`interactivetool_two_entry_points`). The history item's View and stop act on the first entry point only; the panel and list show both. Stopping one entry point stops the job, so the second should leave too.
5. **List page search by status** ("Running", "Starting") and column sorting.
6. **The list page reached directly** at `/interactivetool_entry_points/list` without the side panel.
7. **A failed stop.** The list page shows a message; the panel and the history item show none. Nothing can force a failure in E2E; a Vitest test of the three components would do.
8. **The stopped-elsewhere test under SSE**, once the recorded product bug is fixed: move it into the `InteractiveToolsPanelLiveUpdates` mixin.
