Run via claude-fable-5-2 at unknown effort (the session does not expose it).

# Scope evaluation

**Recommendation: expand.** Two tests is too thin for a PR that introduces an `interactive_tools` selector group, panel helpers and a shared stub base class. Add the eleven tests in "Recommended scope" below (scopes B, C, D and E), in that order. All of them run on the existing database stubs, none changes product behavior, and the client changes are about six inert attributes. Leave out scopes F and G.

This was a read-only evaluation: nothing below was run. Points marked *unverified* come from reading the code.

## Possible Decompositions

The branch is 151 added lines now and would be roughly 450 to 550 after the expansion. Not a recommendation to split; these are the seams.

1. **One PR** (as the sibling extractions landed): stubs, selectors, then one test per commit.
2. **Two PRs by surface.** First: stub base class, `interactive_tools` selectors and helpers, and every Activity Bar panel test (as implemented plus B and the launch list). Second, stacked on it: the list page, the display frame and the history item tests (C, D), which need the `output_hda` stub and the remaining attributes.
3. **Refactor first.** `f68fc48f8c4` (moving the stubs out of `test_entry_point_sse.py`) is behavior-neutral and could land alone, with everything else following.
4. **SSE apart.** The SSE variant class (E) is the only piece that starts another Galaxy and the one most likely to expose a product gap; it can be its own small follow-up without touching the rest.

## Recommended scope

Helper commits first, then one test per commit. Names are suggestions.

| # | Test | Scope |
|---|---|---|
| 1 | `test_interactive_tools_panel_starting_then_running` | B |
| 2 | `test_interactive_tools_panel_drops_tool_stopped_elsewhere` | B |
| 3 | `test_interactive_tools_activity_indicator_counts_tools` | B |
| 4 | `test_interactive_tool_opens_from_panel_name` | C |
| 5 | `test_interactive_tool_display_of_stopped_tool` | C |
| 6 | `test_interactive_tools_list_running_and_stop` | C |
| 7 | `test_interactive_tools_list_search` | C |
| 8 | `test_history_item_stops_interactive_tool` | D |
| 9 | `test_history_item_display_opens_interactive_tool` | D |
| 10 | `test_interactive_tools_panel_launch_list_search_and_open` | B |
| 11 | SSE class: second tool and Starting to Running under `enable_sse_updates` | E |

Helper and attribute commits these need, ahead of the tests:

- **Stubs** (`_base_interactive_tools.py`): an `output_hda_id` argument on `_create_it_job_with_entry_point` that calls `job.add_output_dataset(...)` (tests 8, 9); `_stop_entry_point(name)` that sends `DELETE /api/entry_points/<id>` as the browser's user (tests 2, 5).
- **Selectors with no client change:** `active_tool.starting` (`${_}[data-state="starting"]`); `activity_indicator` (`#activity-interactivetools [data-description="activity indicator"]`); the list page's existing ids (`#interactive-tool-table`, `#interactivetool-search`, `#stop-${id}`, `#link-${id}`, `#external-link-${id}`); the frame's `#galaxy_interactive_tool`; the panel search (`[data-description="filter text input"]` inside the panel).
- **Inert attributes:** `data-description` on the panel's name link (`.tool-link`); on the frame's two error alerts; on the list page's status cell and empty-state alert; on `ContentOptions.vue`'s stop button, which today is only `.delete-btn` plus a localized title, the same class as Delete; `data-tool-id` on the panel's `.tool-item` rows and a `data-description` on its "No matching interactive tools found" message.
- **Helpers** (`navigates_galaxy.py`): `interactive_tool_open(name)` (the source branch's helper, left out of the extraction for lack of a caller), and small list page helpers if tests 6 and 7 repeat steps.

No stock tour under `config/plugins/tours` uses any of these selectors (per the implementation review; `.delete-btn` keeps its class).

## Scopes considered

### A. As implemented

Stub base class, selectors and helpers, and two tests: Running status with new tab link and stop, and a second tool showing without a reload (polling).

| Pros | Cons |
|---|---|
| <ul><li>Done, reviewed, green on both backends</li><li>Smallest review</li></ul> | <ul><li>Two tests for a new selector group and base class</li><li>Covers one of five UI surfaces that read the entry point store</li><li>John asked for expansion on this group</li></ul> |

### B. Panel state transitions, count and launch list (tests 1, 2, 3, 10)

The rest of the Activity Bar panel: an entry point going from Starting to Running, a tool stopped elsewhere leaving the list, the activity's count badge, and the launch list with its search.

| Pros | Cons |
|---|---|
| <ul><li>Tests 1 and 2 cover the two other branches of `updateEntryPoints` (changed entry, removed entry), the function the #24445 bug was in</li><li>Tests 1 to 3 need no client change at all</li><li>Test 10 is the only E2E check that the real toolbox's interactive tools reach the panel</li></ul> | <ul><li>Tests 1 and 2 each wait out one 10 second poll</li><li>Test 10's filtering is already covered by Vitest with mocks</li></ul> |

<details>
<summary>Details</summary>

- **1, Starting to Running.** Create an unconfigured entry point, open the panel, wait for `starting`, assert `open_in_new_tab` is absent (`v-if="tool.target"`), call `_configure_entry_points`, wait for `running` and the link. Catches: change detection or `mergeEntryPoints` breaking, so a tool sits at "Starting..." until reload. Risk low; `GIE_SPAWN` wait covers the poll.
- **2, stopped elsewhere.** Two Running tools, `_stop_entry_point(first)`, wait for the first to be absent with the second still Running. Catches: stale tools lingering in the panel. Risk low. Note `stop()` stops the job, so use two jobs, not one job with two entry points.
- **3, count badge.** Indicator absent with no tools, `1` after one, `2` after a second, `1` after stopping one from the panel. Catches: `InteractiveItem.vue` losing its store binding or `ActivityItem` its indicator. Risk low; assert text with a wait, not a read. It uses the Interactive Tools activity only, so it does not take the Activity Bar group's hide-and-show test.
- **10, launch list.** Integration tests load `test/functional/tools/sample_tool_conf.xml`, which has eight visible interactive tools. Assert `interactivetool_simple` and `interactivetool_two_entry_points` rows, type a query that leaves one, type nonsense for the empty message, clear, click a row and wait for that tool's form. Catches: `getInteractiveTools` or the `/?tool_id=...&version=latest` route breaking. Risk low to medium: `DelayedInput` debounce, and the hidden `interactivetool_hidden_input` must not be asserted either way without checking. Placed last among the panel tests because its value is the lowest of the four.

</details>

### C. List page and display frame (tests 4 to 7)

`/interactivetool_entry_points/list` (where clicking the activity also routes the center panel) and `/interactivetool_entry_points/<id>/display`.

| Pros | Cons |
|---|---|
| <ul><li>Neither route has any E2E coverage; the frame has no test of any kind</li><li>The list page already has stable ids, so little decoration</li><li>Restores `interactive_tool_open`, which the extraction dropped</li></ul> | <ul><li>The iframe points at an unresolvable host, so only its `src` can be asserted</li><li>List page logic overlaps `InteractiveTools.test.js`</li></ul> |

<details>
<summary>Details</summary>

- **4, open from the name.** Click the name link; assert the URL ends `/interactivetool_entry_points/<id>/display` and `#galaxy_interactive_tool`'s `src` equals the entry point's `target` id prefix (compare the id, as the existing `href` check does). Catches: route or `frameUrl` lookup breaking. Risk low to medium: the frame's failed load of `host.invalid` must not trip a page-load wait on either backend; assert the attribute only, never switch into the frame.
- **5, display of a stopped tool.** Stop through the API, navigate to its display URL, assert the "Interactive tool not found. It may have been stopped or expired." alert and no iframe. Catches: a blank page or a frame to a dead URL. Risk low.
- **6, list Running and stop.** On the list page assert the row's status and the external link's `href`, click `#stop-<id>`, wait for the row to go and for "You do not have active interactive tools yet", then check the API as the panel test does. Catches: the list's real DELETE path. Risk low; GButton with a tooltip, so click the button, not the icon.
- **7, list search.** Two tools; filter by one name leaves one row; nonsense shows "No matching entries found for"; clearing restores both. Risk low. Lowest value in this scope; drop it first if the branch needs trimming.

</details>

### D. History item of a running tool (tests 8, 9)

A dataset that is the output of a running interactive tool gets a stop button in place of Delete, and its View button opens the tool.

| Pros | Cons |
|---|---|
| <ul><li>`entryPointsForHda` and both `ContentItem`/`ContentOptions` branches have never been checked at runtime (noted in the #24445 debrief)</li><li>The most used surface: users stop tools from the history</li><li>The stub extension is about five lines</li></ul> | <ul><li>Needs the `output_hda` stub, the only new stub capability</li><li>Test 9 opens a new window on an unresolvable host</li><li>The stubbed dataset is `ok`, not `running` as a real tool's output would be</li></ul> |

<details>
<summary>Details</summary>

- **8, stop from the history item.** Upload a dataset, stub a job with it as output and a configured entry point, wait for the item's stop button, assert Delete is absent, click stop, wait for Delete to return, check the API and that the panel no longer lists the tool. Catches: the `output_datasets_ids` mapping (the API encodes the list through `encode_all_ids`), the `v-if`/`v-else-if` swap, the DELETE. Risk low to medium: the swap waits on the 10 second poll after the stub is created.
- **9, View opens the tool.** Click the item's display button inside `visit_new_window()` (both backends implement it) and assert the new window's URL host starts with the entry point id; the main window must not have navigated to the dataset view. Catches: `onDisplay` falling through to the dataset display. Risk medium: an error page for `host.invalid` in the new tab, whose URL reading may differ between Chrome and Playwright. If it is not stable on both backends in a couple of tries, drop it and say so in the debrief.

</details>

### E. The same updates under SSE (test 11)

A second class with `enable_sse_updates` (and `enable_celery_tasks: False`, as `test_entry_point_sse.py` sets) that reruns the second-tool and Starting-to-Running tests. Polling is off in that mode, so a pass means the push path rendered the change; today SSE is only checked by a timestamp.

| Pros | Cons |
|---|---|
| <ul><li>Closes the gap the review named: both panel tests run on polling only</li><li>Almost no new code if the test bodies are shared through a mixin</li></ul> | <ul><li>Another Galaxy start in the Integration Selenium job</li><li>Must be limited to the two tests whose server step dispatches an event</li></ul> |

<details>
<summary>Details</summary>

*Unverified:* the only `entry_point_update` dispatch is in `InteractiveToolManager.configure_entry_points`. `stop`, `remove_entry_point` and `remove_entry_points` (job end) send nothing. With SSE on and polling off, a tool that is stopped from another tab or whose job ends would then stay listed until the panel remounts or the SSE stream reconnects. So do not subclass the whole panel class under SSE: test 2 would be expected to fail there. If a quick run confirms it, record that as a product observation (below) and keep the SSE class to the two configure-driven tests. This is also why E is last: it is the one most likely to need a decision.

</details>

### F. Tool form launch card and stub-based API tests (not recommended)

`ToolEntryPoints.vue` after submitting an interactive tool, and API tests of `/api/entry_points` built on the stubs.

| Pros | Cons |
|---|---|
| <ul><li>The card is where a user first meets a launched tool</li><li>`test_interactivetools_api.py` is skipped without Docker, so the entry points API has no CI coverage beyond what these UI tests touch</li></ul> | <ul><li>The card needs a real submission; entry points are created at job preparation and the job then fails without a container runtime, so the outcome is a race</li><li>The submit and success flow overlaps `selenium_tool_form_tests`</li><li>API tests make this a different kind of branch</li></ul> |

Worth a follow-up idea for John: a small `test/integration` file reusing the stubs for the `running=true` filter, another user's entry point, and DELETE. Not here.

### G. Other candidates considered and left out

| Candidate | Why not |
|---|---|
| A failed stop | No deterministic way to make the DELETE fail from a stub, and the panel shows nothing when it does; that is a product gap (below), already partly recorded in `BUGS_FOUND.md` |
| Another user's tools are not listed | A negative UI assertion on an API filter; belongs with the API tests in F |
| Activity hidden when `interactivetools_enable` is off | Covered by Vitest (`activity_settings_availability`); needs another Galaxy; sits next to the Activity Bar group still to be extracted |
| Command palette's running tools and Stop action | Another component with its own providers and tests; not an Interactive Tools page |
| One job with two entry points | `stop()` stops the whole job, so the panel shows the sibling until the next poll; an edge case with unclear intended behavior |
| Anything inside the tool's page | No container or proxy on CI |

## Product observations to record, not fix

None looks security-relevant. All are from reading the code and *unverified* at runtime.

1. **SSE mode pushes only on configure.** See E. Stopped or finished tools may linger in the panel, count badge and history item when `enable_sse_updates` is on.
2. **A failed stop from the history item is silent.** `ContentOptions.vue` sets `errorMessage` in the catch and nothing renders it.
3. **A failed stop from the panel is silent.** The store pushes to `messages`, which only the list page renders; the panel's click handler also drops the rejected promise (the list page's version of this is in `BUGS_FOUND.md`).
4. **The display route for a Starting tool shows a danger alert**, "No URL available for this interactive tool.", instead of a starting state. It does switch to the frame once the store refreshes. If test 4 or 5 is extended to this state, assert only the switch.
5. **The history item's stop button reuses `delete-btn`.** Harmless, but it is why test 8 needs its own attribute.
