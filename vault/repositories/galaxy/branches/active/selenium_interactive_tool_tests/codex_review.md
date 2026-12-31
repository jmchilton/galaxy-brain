# Codex review

Run via gpt-6.2-sol at high effort.

Codex reviewed the twice-expanded branch at `19a51e08f44` and reported seven findings. I acted on two, both in the shared panel helpers: `interactive_tools_panel_open_tool` now waits for the frame to show the chosen tool's address, and `interactive_tools_activity_wait_for_count` allows for the badge stopping at 99.

Not acted on:

- **The panel's own first request can deliver the change in the live update tests.** Raised in the last round too. The tests wait for the panel's launch list before changing anything, which leaves a narrow window that can only let a test pass, never fail it; the SSE class also asserts the pushed event.
- **The real launch test would pass if Stop left the process running.** The test covers what the page and the API show. Whether the runner ends the process is job handling, and the plan for this expansion kept job and dataset state after a stop out of these tests because it depends on handler timing.
- **The SSE wait accepts any event type.** The timestamp it reads is what the client exposes, and the helper is `dev`'s, only moved. The live update tests also see the panel change, which only an entry point refresh produces.
- **The helpers find nothing on older servers.** They are new and rely on attributes this branch adds.
- **The SSE waits use `wait_on` rather than the browser condition wait.** `dev`'s code, moved unchanged.

<details>
<summary>Details</summary>

| # | Severity | Finding | Verdict |
|---|---|---|---|
| 1 | P1 | The panel's initial fetch can satisfy the live update assertions (`test_interactive_tools_panel.py`, `_live_update`) | Confirmed as possible, narrow; accepted |
| 2 | P1 | `test_interactive_tool_launched_from_tool_form` passes when Stop leaves the job's process running | Confirmed; out of this test's scope |
| 3 | P2 | `_wait_for_sse_event_after` accepts unrelated event types (`_base_sse.py`) | Confirmed; existing behavior of a moved helper |
| 4 | P2 | `interactive_tools_panel_open_tool` can return the previous tool's frame address | Confirmed; fixed |
| 5 | P2 | Panel helpers time out on servers without the new attributes | Confirmed; accepted |
| 6 | P2 | `interactive_tools_activity_wait_for_count(100)` waits for a number the badge never shows | Confirmed (`ActivityItem.vue` caps at 99); fixed |
| 7 | P3 | The SSE helpers duplicate the shared browser condition wait | Confirmed; left as on `dev` |

With finding 4 fixed, `test_interactive_tool_opens_from_panel` no longer compares the frame's address with the new tab link itself, since the helper waits for exactly that.

Coverage note from Codex: its local sandbox did not start, so it read the branch from GitHub at `19a51e08f44`, which was the pushed head; the review was static.

</details>
