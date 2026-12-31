# A Starting interactive tool opens a blank tab from its dataset and shows a danger alert on its display page

Found 2026-12-31 by `gx_workhorse` while expanding `selenium_interactive_tool_tests` (branch record: `vault/repositories/galaxy/branches/active/selenium_interactive_tool_tests/`). Seen on upstream `dev` at `16190f537e1`. Not security-relevant. Two symptoms of one gap: the client has no "not ready yet" handling for an entry point without a `target`.

## 1. Dataset View button opens a blank tab (observed in a browser)

- Galaxy with `interactivetools_enable: true`. Launch `interactivetool_output_and_sleep` (test tool, no container) from its tool form. The local runner starts the job and Galaxy creates the entry point, which stays unconfigured ("Starting", `active: false`, no `target`).
- In the history panel, click View (the eye) on the tool's output dataset.
- The page calls `window.open(null, "_blank")`: a blank tab opens.
- Code: `onDisplay` in `client/src/components/History/Content/ContentItem.vue` opens `entryPointsForHda[0]?.target` whenever the dataset has an entry point. The button is present and enabled in that state.
- Expected, as a design question: disable the button or show the dataset's normal view/"tool is starting" until the entry point is active.

## 2. Display page shows a danger alert while the tool is Starting (observed), and after it is stopped while displayed (code reading)

- Open `/interactivetool_entry_points/<id>/display` for a Starting entry point (the list page links there; the panel's link does too).
- The page shows the danger alert "No URL available for this interactive tool." until the entry point becomes active, at which point the frame appears without a reload (the branch has a test of that transition; it asserts the frame, not the alert).
- If the tool is stopped from elsewhere (for example the activity panel) while the page is open, the frame goes away (tested on the branch). From reading `client/src/components/InteractiveTools/InteractiveToolFrame.vue`, the same "No URL available" alert then shows, because `error` ("... not found") is only set in `onMounted`; a fresh load of the same address says the tool was not found instead. Not observed directly.
- Expected: a neutral "starting" state for the first case, and the "not found"/"stopped" message for the second.

## Also seen, probably fine

- Stopping one entry point of a job with two removes that row at once; the sibling leaves at the next poll, when its job is no longer active. Under `enable_sse_updates` it stays, which is `sse_entry_points_stale_after_stop`.
- The Activity Bar's count is per entry point, not per tool.

## Tests

The branch's integration Selenium tests (`test/integration_selenium/test_interactive_tools_{list,history}.py`) set these states up without Docker and deliberately avoid asserting the behavior above; a fix could extend them.
