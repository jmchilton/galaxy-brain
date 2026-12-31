Run via Claude Fable 5.2; effort inherited from the coordinating session.

# Test challenges debrief

The branch adds no unit or API tests, so the challenge covered its 21 integration Selenium tests and their helpers, concentrating on the eight added by the second expansion. Every test fails without the behavior it covers, and none asserts a recorded product bug. I strengthened one test; nothing was dropped. The commit structure is unchanged (24 commits, one test per commit); the new head is `a23965b04d9`, not pushed.

## Change made

- **`test_interactive_tool_launched_from_tool_form`** (`dd00a449273`). After the tool was stopped from its output dataset, the test checked the panel and the API but not the card it had just followed. It now also waits for the card's open link to go and asserts the badge reads "0 active". Both come from the shared store, which the history item's stop updates at once, so neither depends on the job handler's timing. The card's final title (waiting or none) is still not asserted.

`git diff 19a51e08f44 a23965b04d9` is three added lines in `test_interactive_tools_history.py`. The fixup squashed without a conflict.

## Checks

| Check | Result |
|---|---|
| Red check: the Explore tab's prefill disabled in `DatasetExplore.vue` (`launchTool` no longer adds the input to the address), `test_dataset_explore_tab_lists_interactive_tools`, Playwright | failed at its last assertion, with "2: Test_Dataset" selected; client file restored |
| `test_interactive_tool_launched_from_tool_form` (changed) and `test_dataset_explore_tab_lists_interactive_tools` (after the restore), Playwright, on the rebased branch | 2 passed in 87 s |
| ruff and black on `test_interactive_tools_history.py` | clean |

No Selenium pass, as instructed. The other 19 tests were not rerun after the rebase onto current `dev`; their code is unchanged.

## Would each of the eight new tests fail without what it covers?

By reasoning against the client code, except the red-checked one.

| Test | Fails when |
|---|---|
| `launched_from_tool_form` | the success page has no card, the card never hears of the entry point Galaxy creates, it stays Starting after the port is routed, its link goes elsewhere, the real output dataset has no stop button, or the stop is local only |
| `launched_card_links_to_list` | the card's "All Interactive Tools" action does not route to the list, or the list omits a tool that is still Starting |
| `list_starting_then_running` | a Starting row has a new tab link, the search ignores the status, or the open page never moves to Running |
| `dataset_explore_tab` | the tab omits the tabular tool, lists a tool with no data input, shows the generic group expanded, the search does not filter, or the form is not prefilled (red-checked: the form picks hid 2) |
| `display_starting_then_running` | the page frames something before the tool has an address, or never frames the tool once it has one |
| `display_of_tool_stopped_from_panel` | the page keeps the stopped tool framed |
| `panel_stop_ends_sibling_entry_point` | the two entries share an address, or the sibling stays listed or running after the stop |
| `command_palette_lists_interactive_tools` | `it:` does not set the scope, a section is missing, the scoped search does not filter, Escape drops the scope, or choosing a running tool does not open its page |

## Challenged and left alone

- **`frame.no_url` in the display page test.** The test waits on the element that stands in for the frame while a Starting tool has no address. That element is today's danger alert, which is recorded bug (b). The test uses it only as the marker that the page has loaded and found the tool: it asserts neither the text nor the alert kind. A fix that keeps a placeholder there needs to keep the `data-description`; one that removes it will have to touch this wait. The alternative gate (the loading span going away) needs two more selectors and proves less, so I kept the marker. Say if you want it changed.
- **A second real job for the card's link test.** The card only renders on the tool form's success page, so a stubbed job cannot show it. Folding the click into the launch test would break one test per commit. Settled in the rescope review; unchanged.
- **The stop in the display page test is the panel's.** A tool stopped elsewhere leaves the frame only after a poll; `drops_tool_stopped_elsewhere` covers that path.
- **The list search for "Starting"** could in theory match a Running tool's address, which holds an encoded id and a token. Eight given letters in a row; not worth a different query.
- **The palette test's `wait_for_option("interactivetool_simple")`** can pass before the debounced search lands, since that tool is first in the unfiltered list. The wait for the Running section to go follows it and cannot pass early.
- **The Explore test's `assert_absent_or_hidden` on the generic tool** would pass if the tool were missing altogether; the wait for it after the toggle rules that out.
- **Helper use.** The launch goes through `tool_set_value` and `tool_form_execute`; the palette test uses only `command_palette_*`; the stubs, `_live_update`, `_assert_stopped` and `_assert_entry_point_address` are shared by all three files. No HTTP call is repeated outside a helper.

## Flakiness by construction

Nothing found. On the two tests that launch a real job:

- **Starting is stable.** Without a container nothing routes the port, so the entry point stays unconfigured until the test stubs it. The Starting assertions cannot be overtaken.
- **Waits.** The card's Starting state waits 45 s (`JOB_COMPLETION`) for the handler to prepare the job plus one 10 s poll; the active state waits 30 s (`GIE_SPAWN`) for one poll. CI's timeout multiplier scales both.
- **The job outlives the test.** `sleep_time` is 300; the launch test stops it itself and `@managed_history` cancels it in the other, and after a failure.
- **A retry** gets a new history, and `_launched_entry_point` reads by history, so a job left by a failed attempt is not picked up. The panel is addressed by the name "Sleeping IT"; an entry left from a first attempt would be cancelled with its history before the retry starts.
- **The database read** rolls back before each poll, so the test's session sees what the job handler commits.
- **The new card assertions** read the store the panel reads, after the wait for the panel to drop the tool.

Elsewhere: every wait on a polled change uses `GIE_SPAWN` against the 10 s poll, and each test has a fresh user.

## The 13 older tests

A lighter fresh read found nothing to change. The points in [`earlier_drafts/2/test_challenges_debrief.md`](earlier_drafts/2/test_challenges_debrief.md) still hold: its four strengthenings are in place, and the mount-fetch window, the SSE timestamp and the repeated id lookup stand as argued there (that last one is gone, replaced by `EntryPointHandle`).

## Missing coverage worth adding

Not added, per the task; in rough order of value.

1. **The card's grid for a job with several entry points** ("1/2 active", one button per entry point). Needs a container-free test tool with two entry points.
2. **The stopped-elsewhere and sibling tests under SSE**, once recorded bug (a) is fixed: move both into the live updates mixin.
3. **A Starting tool's dataset View and its display page message**, once recorded bug (b) is fixed.
4. **The history item of a job with two entry points**: one stop button that ends both.
5. **The palette's Stop action** on a running tool.
6. **The Explore tab's "via conversion" match** and a tool with no input to prefill ("select dataset in form").
7. **A batch run's card hint** ("+N jobs, paginate to view").
8. **List page column sorting**, and a failed stop's message (the latter fits Vitest).
9. **API tests on the stubs** (`GET entry_points?running=true` for two entry points and after a stop); a branch of their own.
