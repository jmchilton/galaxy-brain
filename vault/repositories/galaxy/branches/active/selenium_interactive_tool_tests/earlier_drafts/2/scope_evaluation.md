Run via Claude Fable 5.2 at high effort.

# Scope evaluation (round 2)

**Recommendation: expand once more.** Add candidates 1 to 5 in "Recommended scope" below, about nine tests; candidates 6 and 7 are optional. The most valuable one is new since round 1: `interactivetool_output_and_sleep` is an interactive test tool with no container requirement, so an interactive tool can be launched through the tool form on CI. That reaches the tool form's entry point card and a history dataset that is really running, which round 1 ruled out. Everything stays tests, selectors and inert attributes; three behaviors that look like product bugs are listed to record, not assert.

This was a read-only evaluation of the committed branch at `8cdf5ab929b`. Nothing was run, so every statement about runtime behavior comes from reading the code.

## Possible Decompositions

The branch adds 586 lines and removes 160 across 15 files; the expansion would add roughly 300 to 400. Not a recommendation to split.

1. **One PR**, as the sibling extractions landed: SSE mixin, stubs, selectors, then one test per commit.
2. **SSE refactor first.** `a39e8674b80` (`_base_sse.py`, used by four existing SSE test files) changes no test's behavior and touches files nothing else here does. It can land alone.
3. **By surface.** First: stubs, selectors, helpers and the Activity Bar panel tests with their SSE class. Second, stacked: list page, display page and history item tests. Third, if the expansion is made: the launch test and the surfaces outside the Interactive Tools pages (dataset Explore tab, command palette).
4. **Stubbed and launched apart.** Everything on database stubs as one PR; the launch test (candidate 1) as its own, since it is the only test that runs a job and the one most likely to need CI tuning.

## Recommended scope

In order of value. Each test gets its own commit after the helper commits. Put new tests in the existing classes where the surface fits; one new class for candidate 1 is worth its 30 to 60 seconds if mixing it into the history class reads badly.

| # | Candidate | Tests | Rough size |
|---|---|---|---|
| 1 | Launch an interactive tool through the tool form | 1 or 2 | 70 to 90 lines, 6 selectors, 1 or 2 inert attributes |
| 2 | List page: Starting to Running, reached directly | 1 | 25 lines, 1 selector |
| 3 | Dataset view's Explore tab | 1 | 40 lines, 4 selectors, no client change |
| 4 | Display page: Starting to Running; stopped while displayed | 2 | 40 lines, 1 selector |
| 5 | A job with two entry points | 1 or 2 | 45 lines, 10 lines of stub |
| 6 | Command palette's `it:` scope (optional) | 1 | 30 lines, 1 selector |
| 7 | Entry points API tests on the stubs (optional, could be its own PR) | 5 or 6 | 80 lines in `test/integration` |

## Scopes considered

### A. As implemented

Thirteen tests (16 collected) on database stubs: the panel, the activity count, the launch list, the list page, the display page of a stopped tool, the history item, and two live update tests under SSE.

| Pros | Cons |
|---|---|
| <ul><li>Reviewed, challenged and polished; green on Playwright</li><li>Every Interactive Tools page has at least one test</li></ul> | <ul><li>Nothing launches a tool, so `create_interactivetool`, the entry point card and a running output dataset are untested</li><li>The Starting state is covered on one of three pages</li><li>Two surfaces that only exist with `interactivetools_enable` (Explore tab, palette scope) have no E2E test and cannot get one in the main Selenium suite</li></ul> |

### 1. Launch through the tool form

Open `interactivetool_output_and_sleep` from the panel's launch list, set `sleep_time`, run it, and follow the entry point card on the success page from waiting to an open link; then stop the tool from its running output dataset.

| Pros | Cons |
|---|---|
| <ul><li>The only test where Galaxy itself creates the entry point, at job preparation</li><li>First coverage of `ToolEntryPoints.vue` in a browser, and of the `produces_entry_points` branch in `ToolForm.vue` and `ToolSuccess.vue`</li><li>The output dataset is in the `running` state, as a real tool's is; the stubbed one is `ok`</li><li>No new test tool: it is already in `sample_tool_conf.xml`</li></ul> | <ul><li>Runs a job; unverified that it stays Running under the integration suite's local runner</li><li>A `sleep` process must be stopped at the end of the test</li><li>The port routing is still stubbed</li></ul> |

<details>
<summary>Details</summary>

- **Why it should work.** The tool has no `<container>`, so the local runner runs `echo ...; sleep N` directly. `LocalJobRunner._handle_container` polls `check_for_entry_points`, finds no `container_runtime.json` and keeps the entry point unconfigured while the process lives. `test_pulsar_embedded_failed_job.py` already runs this tool with `sleep_time: 600`. Spike this first; if the job does not stay Running, drop the candidate and say so in the debrief.
- **Builds on.** `interactive_tools_panel_open`, `panel.tool(tool_id=...)`, the existing `tool_set_value` and `tool_form_execute`, `_running_entry_points()` (its `job_id` gives the job to configure, after `_decode_id`), `_configure_entry_points(job_id)`, `interactive_tools_panel_active_tool`, and `history_panel.content_item.stop_interactive_tool_button`.
- **Steps and what they pin.**
  1. Run with `sleep_time` around 120. The success page shows the Interactive Tools card (`#tool-entry-points`).
  2. Wait for the card's "waiting for it to become active" state with badge "0 active" and no open action; the panel lists "Sleeping IT" as Starting. Pins: entry points created at job preparation reach the client by polling, and `entryPointsForJob` matches the submitted job's id.
  3. `_configure_entry_points`. The card moves to "There is an Interactive Tool session available", badge "1 active", and offers "Open Sleeping IT" whose `href` contains the entry point id. Pins the card's active state and its link.
  4. The history item for `notebook` shows the stop button; click it; the tool leaves the panel and the API. Pins `output_datasets_ids` for a real job and a stop that ends a real process.
- **Selectors.** A `tool_entry_points` group (or `interactive_tools.card`): the card, its title, the `entry-points-counter` badge, the `go-to-interactive-tool` and `go-to-all-interactive-tools` actions. `GCard` builds ids from a generated card id, so either match by id prefix (`[id^="g-card-action-go-to-interactive-tool-"]`) or add one inert `data-entry-point-card-state` attribute on the card's wrapper in `ToolEntryPoints.vue`. Prefer the attribute for the state, as the panel and list already do.
- **Address form.** This tool's entry point does not require a domain, so its target is a path (`/interactivetool/ep/<id>/<token>/`), not a subdomain. `_assert_entry_point_address` checks for `//<id>-` and needs a path form too.
- **Do not assert.**
  - The first card state, "Waiting for Interactive Tool session(s) to become available": it lasts only until job preparation.
  - The dataset's state after the stop, or the card's final state: `stop_without_failing` ends the job as a normal completion and the timing is the handler's.
  - The dataset's View button while the tool is Starting (see observation 1 below).
- **Cleanup.** Stop the entry point through the API in a `finally` if the UI stop did not happen.
- **Second test, if cheap.** The card's "All Interactive Tools" action routes to the list page, which lists the launched tool.

</details>

### 2. List page: Starting to Running

A Starting tool on `/interactivetool_entry_points/list`, opened by address, becoming Running without a reload.

| Pros | Cons |
|---|---|
| <ul><li>The panel has this test and the list page does not (missing coverage 1 and 6 in the test challenge)</li><li>Both list tests reach the page through the activity; this one uses the route</li><li>No client change: `data-entry-point-state="starting"` is already there</li></ul> | <ul><li>Waits out one 10 second poll</li><li>Overlaps the panel test in what the store does</li></ul> |

<details>
<summary>Details</summary>

- **Builds on.** `_create_it_job_with_entry_point`, `_configure_entry_points`, `_mark_page` and `_assert_page_not_reloaded`, the `interactive_tools.list` selectors.
- **Steps.** `self.get("interactivetool_entry_points/list")`; wait for `list.starting(id=...)` and its "Starting" text; `list.open_in_new_tab` absent; type "Starting" in the search with a second, Running tool present and check only the Starting row stays (the filter reads the status column); clear; configure; wait for `list.running` and the new tab link.
- **Selector.** `starting: '#status-${id}[data-entry-point-state="starting"]'`.
- **Bug risk.** None seen. The entry point id is only known through `_running_entry_points()`, which lists unconfigured entry points too.

</details>

### 3. Dataset view's Explore tab

With Interactive Tools on, a dataset's view has an Explore tab listing the interactive tools that accept it; choosing one opens its form with the dataset filled in.

| Pros | Cons |
|---|---|
| <ul><li>A page that lists interactive tools and has no E2E test</li><li>The tab only exists with `interactivetools_enable`, so it can only be tested from this base class</li><li>Checks the real toolbox, `GET /api/tools/data_inputs`, the datatype mapper and the tool form's prefill together</li><li>`data-tool-id` and `data-match` are already on the rows</li></ul> | <ul><li>Not an entry point page; it widens the branch from "running tools" to "Interactive Tools on"</li><li>Matching logic has Vitest and API tests already</li></ul> |

<details>
<summary>Details</summary>

- **Builds on.** `BaseInteractiveToolsSeleniumIntegration` for the setting, `dataset_populator.new_dataset(..., file_type="tabular")`, the `dataset_view` selector group, the tool form's existing parameter readers.
- **Steps.** Upload a tabular dataset; open `/datasets/<id>/explore` (or the tab); `interactivetool_tabular_input` is listed with `data-match="direct"`; `interactivetool_any_input` is under the collapsed "General-purpose" group and shows after expanding it; `interactivetool_simple` (no data input) is absent; searching narrows the list; clicking the tabular tool opens its form with the dataset selected in `infile`.
- **Selectors.** `dataset_view.explore_tab` (by the tab's title, as its neighbours are), and an `explore` child: `item` (`.dataset-explore-item[data-tool-id="${tool_id}"]`), `generic_toggle`, `search`, `no_match`.
- **Do not assert.** `interactivetool_hidden_input` either way, the order of rows, or the count in "General-purpose (N)"; other tests add tools to that list.
- **Bug risk.** Low. If the form does not show the dataset selected, that is a finding to record, not to work around.
- **Check first.** That `selenium_tool_form_tests` adds no `dataset_view` selectors on the same lines, so the two branches still merge cleanly.

</details>

### 4. Display page: Starting, and stopped while displayed

The display page of a tool that is not Running yet, and of one that stops while it is shown.

| Pros | Cons |
|---|---|
| <ul><li>The frame's two other states; today only "stopped before the page loaded" is tested (missing coverage 2 and 3)</li><li>Stopping from the panel with the tool open in the center is the ordinary way to stop a tool</li><li>The `interactive tool frame no url` attribute is already on the branch with no selector using it</li></ul> | <ul><li>Both states show a message that looks wrong (observation 2), so the tests can only assert the frame</li></ul> |

<details>
<summary>Details</summary>

- **Builds on.** The stubs, `interactive_tools_panel_open_tool`, `interactive_tools_panel_stop_tool`, `_assert_entry_point_address`, the `interactive_tools.frame` selectors.
- **Test 1, Starting.** Stub an unconfigured entry point; open its display address; wait for `frame.no_url` as a marker of the state and assert the frame is absent; mark the page; configure; wait for the frame and check its address. Pins: the display page picks up the tool's address when it becomes Running, without a reload.
- **Test 2, stopped while displayed.** Open a Running tool from the panel; stop it with the panel's stop button; wait for the frame to be absent. Pins: a stopped tool's page stops showing the tool. No poll wait, since the panel removes the entry from the shared store.
- **Selector.** `frame.no_url: '[data-description="interactive tool frame no url"]'`.
- **Do not assert.** The alert's wording or that it is a danger alert, in either test; `frame.error` being absent in test 2; the address staying on `/display`.
- **A third variant** (stopped elsewhere, so the poll removes it) costs a 10 second wait and adds little over `drops_tool_stopped_elsewhere`; leave it out.

</details>

### 5. A job with two entry points

One job with two entry points, as `interactivetool_two_entry_points` makes: both are listed, and stopping one ends both.

| Pros | Cons |
|---|---|
| <ul><li>Every current test has one entry point per job; the panel and list key rows by entry point, the history item and the server by job</li><li>Pins the server rule that stopping an entry point stops its job (missing coverage 4)</li></ul> | <ul><li>The sibling leaves by polling, a 10 second wait</li><li>The history item's choice of entry point is arbitrary, so only part of it can be asserted</li><li>The card's grid for several entry points stays untested (needs a launch; see below)</li></ul> |

<details>
<summary>Details</summary>

- **Stub change.** Let `_create_it_job_with_entry_point` take several names, or add `_add_entry_point(job_id, name, tool_port)`; give each its own `tool_port` so `_configure_entry_points` routes both.
- **Test 1, panel.** Both entries Running, each new tab link carrying its own entry point id; stop the first from the panel; the second leaves within a poll (`GIE_SPAWN` wait) and the API lists neither. Polling class only: under SSE the sibling stays, which is the recorded bug.
- **Test 2, history item (optional).** With `output_hda_id`, the item shows one stop button; View asks for a window whose address belongs to one of the two entry points; stop ends both.
- **Do not assert.** Which entry point View opens or stop names (`entryPointsForHda(...)[0]`), the activity count for the job (it counts entry points, so 2 for one tool; intent unclear), or that the sibling leaves at once.
- **Not here.** The card's grid of entry point buttons ("There are multiple Interactive Tool sessions available", "1/2 active") needs a launched job with two entry points. `interactivetool_two_entry_points` requires a container; without one its command exits at once. A container-free copy that sleeps would be a new test tool. Worth it only if candidate 1 lands smoothly; Vitest covers the grid.

</details>

### 6. Command palette's `it:` scope (optional)

The palette's interactive tools scope lists the user's running tools with a Stop action, and the tools that can be launched.

| Pros | Cons |
|---|---|
| <ul><li>The scope is gated on `interactivetools_enable`; `test_command_palette.py` runs in the main suite and cannot reach it</li><li>`command_palette_*` helpers and selectors exist</li></ul> | <ul><li>A different component; the provider has Vitest tests</li><li>The Stop action is a keyboard or secondary control that needs one more selector, and may differ between backends</li></ul> |

<details>
<summary>Details</summary>

- **Builds on.** `_create_active_entry_point`, `command_palette_open`, `command_palette_type`, `command_palette_wait_for_option`, `command_palette_click_option`, `interactive_tools.frame`.
- **Steps.** Type the scope prefix; the "Running" section lists the stubbed tool and the "Available" section lists `interactivetool_simple`; choosing the running tool routes to its display page and shows the frame.
- **Stop action.** Add it only if `palette option secondary` can be triggered the same way on both backends in a couple of tries.
- **Bug risk.** Low. A failed stop is swallowed here by design (`.catch(() => {})`).

</details>

### 7. Entry points API tests on the stubs (optional)

A small `test/integration` file for `GET /api/entry_points`, `GET .../access` and `DELETE`: the `running=true` filter, another user's job and entry point refused, an anonymous user seeing none, and the access messages for a Starting and a stopped tool.

| Pros | Cons |
|---|---|
| <ul><li>`test_interactivetools_api.py` needs Docker, so this API has no CI coverage beyond what the UI tests touch</li><li>The right place for the other-user and anonymous questions; in the UI they are negative assertions on a server filter</li><li>`test/integration/test_entry_point_sse.py` has its own copy of the stub that could share one</li></ul> | <ul><li>Not Selenium; a different CI job on a branch named for Selenium tests</li><li>Sharing the stub across `test/integration` and `test/integration_selenium` needs a home for it</li></ul> |

Reasonable as a separate small branch. If an access check turns out not to hold, treat it per `SECURITY_REPORTS.md` and stop; from reading, `index`, `access_entry_point` and `stop_entry_point` all go through `can_access_job`.

### Considered and left out

| Candidate | Why not |
|---|---|
| Another user's or an anonymous user's tools in the UI | Server-side filter; belongs with candidate 7. The base class registers a user, and an anonymous stub needs a session id the test cannot easily get |
| Workflow surfaces | Found none: nothing under `client/src/components/Workflow` lists interactive tools or reads the entry point store |
| A failed stop | Nothing can force one in E2E; Vitest material, and the silent failure is known (`BUGS_FOUND.md`) |
| List page column sorting | `GTable` behavior, not Interactive Tools |
| Stopped elsewhere under SSE | Fails until `sse_entry_points_stale_after_stop` is fixed; move the test into the mixin with that fix |
| A tool whose job ends by itself | Possible with candidate 1's tool and a short sleep, but timing-based; and under SSE it is the recorded bug again |
| Activity hidden when Interactive Tools is off | Another Galaxy start; next to the Activity Bar group still to be extracted |
| Anything inside a tool's own page | No container or proxy on CI |

## Product observations to record, not assert

None looks security-relevant. All are from reading the code.

1. **View on the output of a Starting tool opens a blank tab.** `ContentItem.vue`'s `onDisplay` calls `window.open(entryPoint.target, "_blank")` whenever the dataset has an entry point, and a Starting one has no target. Reachable with candidate 1; worth an incubating issue once seen in a browser.
2. **The display page's messages do not match the tool's state.** A Starting tool shows the danger alert "No URL available for this interactive tool." A tool stopped while displayed shows the same alert, where a fresh load of the same address says "Interactive tool not found. It may have been stopped or expired."; the page also stays on the dead address. One incubating issue would cover both.
3. **The activity count is entry points, not tools.** A two entry point tool counts as 2. Possibly intended; note it in the debrief.
4. **Already recorded:** stale entries under SSE (`sse_entry_points_stale_after_stop`), which also covers a sibling entry point and a job that ends by itself; and the silent failed stop from the panel and the history item.
