# Codex review

Codex (`gpt-6.2-sol`, high effort) reviewed the expanded branch at `8ff0c3a98ad` and reported seven findings. I acted on four: the SSE settings and waits copied in four test files are now one `SSEUpdatesMixin` in `_base_sse.py`, the history View test checks the window target, the list test checks the displayed "Running" label, and the stopped-tool test keeps a second tool running.

Not acted on:

- **A pending panel-mount request can deliver the change in the live update tests.** The tests already wait for the panel's launch list, after which that request is on its way; for it to matter, the server would have to answer it later than a browser round trip plus the test's database writes. In the SSE class the pushed event is asserted separately. It can only make a test pass when it should fail, never the reverse.
- **Panel helpers address a tool by name, and one user's tools can share a name.** The panel shows no other handle; the helper's docstring now says the name has to be unique. Tests use random names.
- **The helpers find nothing on older servers.** As in the first round: they rely on attributes this branch adds, and they are new, so nothing that worked stops working.

<details>
<summary>Details</summary>

| # | Severity | Finding | Verdict |
|---|---|---|---|
| 1 | P1 | A pending mount request can satisfy the live update tests (`test_interactive_tools_panel.py`, `_expect_live_update`) | Confirmed as possible, narrow; accepted |
| 2 | P1 | `interactive_tools_panel_active_tool` cannot tell two entry points with one name apart | Confirmed; documented on the helper |
| 3 | P2 | Panel helpers time out against servers without the new attributes | Confirmed; accepted |
| 4 | P2 | The history View test passes if the tool opens in the current tab | Confirmed; the recorder keeps the target and the test asserts `_blank` |
| 5 | P2 | The list test checks `data-entry-point-state` but not the label | Confirmed; text assertion added |
| 6 | P2 | The stopped-tool test has no other tool that a wrong selection could show | Confirmed; a second running tool added |
| 7 | P3 | `SSEUpdatesMixin` duplicated what `test_notification_sse.py`, `test_sse_reconnect.py` and `test_quota_meter_sse.py` each define | Confirmed; all four now use `_base_sse.py`, as a refactor commit ahead of the rest |

Coverage note from Codex: its local sandbox failed to start again, so it read the branch from GitHub at `8ff0c3a98ad`, which was the local head.

</details>
