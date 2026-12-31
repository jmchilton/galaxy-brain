Follow-up to 🔀 #25627 and 🔀 #25628 - twenty browser tests of every page that shows interactive tools (the activity panel, the list of active tools, a tool's display page, the history item, the tool form's card, a dataset's Explore tab and the command palette); tests, test helpers and inert attributes only.

On `dev`, no browser test opens any of these pages. The one browser test that sets `interactivetools_enable`, `test_entry_point_sse.py`, checks that a pushed event reaches the client and looks at none of these pages. The API tests in `test/integration/test_interactivetools_api.py` need Docker. So the stop button in three places, a tool going from Starting to Running in front of the user, the Explore tab from 🔀 #24681 and the command palette's `it:` scope have only Vitest behind them.

| The panel and the list, two tools running | A tool launched from its form | A dataset's Explore tab |
| --- | --- | --- |
| ![The Interactive Tools activity panel with two active tools, each Running with a new tab link and a stop button, a count of 2 on the activity, and the same two tools as Running rows in the Active Interactive Tools list in the center](screenshots/interactive_tools_panel_two_tools.png) | ![The success page of interactivetool_output_and_sleep with a card reading There is an Interactive Tool session available, 1 active and an Open Sleeping IT button; the panel lists Sleeping IT as Running and the history item has a stop button](screenshots/interactive_tool_launched_running.png) | ![The Explore tab of a tabular dataset listing interactivetool_conditional_input and interactivetool_tabular_input, then a General-purpose group of two more tools](screenshots/dataset_explore_tab.png) |

***No product behavior changes and no product bug is fixed.*** The client changes are attributes on six Vue components that only tests read (`data-description`, `data-entry-point-state`, `data-entry-point-name`, `data-entry-point-card-state`, `data-tool-id`, and an `id` on the list's status cell), with one computed value and one field on an existing one to feed them. The tests assert only behavior of `dev` that is meant; where a page misbehaves on `dev`, they look away from it, as listed under "What the tests leave alone".

***Nothing here needs Docker or the interactive tools proxy, and neither is tested.*** Sixteen tests insert a running job and its entry point rows, as `test_entry_point_sse.py` already did. Two launch `interactivetool_output_and_sleep` under the local runner, where the entry point stays Starting until the test marks it configured. The other two, of the panel's launch list and the Explore tab, need no running tool.

| Page | Tests | What they do in the browser |
| --- | --- | --- |
| Activity panel | 8 | Stop a Running tool; see a second tool arrive and a Starting tool turn Running without a reload; lose a tool stopped elsewhere; stop one of a job's two entry points; read the activity's count; open a tool in the center panel; search the list of tools to launch |
| List of active tools | 3 | Stop from the list; search it; watch a Starting row turn Running and gain its new tab link |
| Display page | 3 | A stopped tool; a Starting tool that turns Running and is framed; a framed tool stopped from the panel |
| History item | 2 | Stop a running tool from its output dataset; open it from the dataset's View button |
| Tool form | 2 | Launch a tool, follow its card from Starting to active, stop it from its dataset; follow the card's link to the list |
| Explore tab | 1 | See the tools that accept the dataset, search them, and open one with the dataset prefilled |
| Command palette | 1 | Type `it:`, search the scope, and open a running tool from it |

***Only the panel's two live update tests also run with pushed events (SSE) on; every other test runs with the client polling.*** Those two, `test_interactive_tools_panel_shows_second_tool` and `test_interactive_tools_panel_starting_then_running`, are collected a second time with polling off, where they also check that an event came with each change. `test_interactive_tools_panel_drops_tool_stopped_elsewhere` and `test_interactive_tools_panel_stop_ends_sibling_entry_point` cannot join them: with pushed events on, Galaxy on `dev` sends no event when a tool stops, so an open page keeps listing it. ***This PR does not change that.***

***Pull request CI runs `test/integration_selenium` under Playwright only.*** The new tests also pass under the Selenium backend, in a local run of the four new files and the four SSE files.

***The first four commits are helpers, each of the next twenty adds one test, and the last collects the panel's live update tests a second time.*** Of the four, two only move code `dev`'s SSE tests already had into base classes, one adds the entry point stubs, and one holds the selectors, page helpers and attributes.

<details><summary>All twenty tests</summary>

| File | Test | Checked |
| --- | --- | --- |
| `test_interactive_tools_panel.py` | `test_interactive_tools_panel_running_and_stop` | A Running tool and its new tab link's address; after its stop button it leaves the panel and the API |
| | `test_interactive_tools_panel_shows_second_tool` | A tool created while the panel is open appears beside the first |
| | `test_interactive_tools_panel_starting_then_running` | A Starting tool has no new tab link, then turns Running and gains one |
| | `test_interactive_tools_panel_drops_tool_stopped_elsewhere` | A tool stopped through the API leaves the open panel |
| | `test_interactive_tools_panel_stop_ends_sibling_entry_point` | Stopping one of a job's two entry points ends the other |
| | `test_interactive_tools_activity_counts_tools` | The activity's badge follows the number of active tools |
| | `test_interactive_tool_opens_from_panel` | The panel's link frames the tool's address in the center panel |
| | `test_interactive_tools_panel_launch_list` | The list of tools to launch, its search and its empty message |
| `test_interactive_tools_pages.py` | `test_interactive_tools_list_running_and_stop` | A Running row, its new tab link, and the empty list after its stop |
| | `test_interactive_tools_list_search` | The search filters by name and shows its no match message |
| | `test_interactive_tools_list_starting_then_running` | A Starting row has no new tab link and is found by a search for its status; the open page moves it to Running |
| | `test_interactive_tool_display_of_stopped_tool` | The display page of a stopped tool says it was not found and frames nothing |
| | `test_interactive_tool_display_starting_then_running` | Nothing is framed until the tool has an address, then the tool is |
| | `test_interactive_tool_display_of_tool_stopped_from_panel` | The frame goes when the tool is stopped from the panel |
| | `test_command_palette_lists_interactive_tools` | `it:` sets the scope, the search filters it, and a running tool opens from it |
| `test_interactive_tools_history.py` | `test_history_item_stops_interactive_tool` | The dataset's stop button ends the tool |
| | `test_history_item_display_opens_interactive_tool` | The dataset's View button points at the tool's address, in a new tab |
| `test_interactive_tools_launch.py` | `test_interactive_tool_launched_from_tool_form` | The card goes from Starting, "0 active", to "1 active" with a link to the tool, and back to "0 active" after a stop from the dataset |
| | `test_launched_interactive_tool_card_links_to_list` | The card's "All Interactive Tools" action opens the list with the tool on it |
| | `test_dataset_explore_tab_lists_interactive_tools` | The tab lists the tabular tool, keeps the general group apart, filters, and prefills the form with the dataset |

</details>

<details><summary>What the helper commits add for test authors</summary>

- **`BaseSSESeleniumIntegration`** (`_base_sse.py`). The settings and the "connected" and "event after" waits that `dev`'s four SSE test files each defined; all four now derive from it, with the timeouts each had.
- **`BaseInteractiveToolsSeleniumIntegration`** (`_base_interactive_tools.py`). Sets `interactivetools_enable` and holds the stubs: a running job with one or two entry points, optionally with an output dataset, configured or not; a stop through the API; and checks of a tool's address and of a stopped tool. `_live_update()` wraps a change the open page should follow.
- **`interactive_tools` selectors** in `navigation.yml` for the panel, the list, the frame, the card and the Explore tab, and `interactive_tools_*` helpers in `navigates_galaxy.py` to open the panel, find an active tool by name, wait for Running, stop, open a tool and read the activity's count.
- **`data-entry-point-state`, not `data-state`.** Galaxy's stylesheets color `[data-state=...]`, so the tests' attribute has a name nothing styles.

</details>

<details><summary>What the tests leave alone</summary>

- A real container, the proxy, and whether a stopped job's process ends.
- The card's grid for a job with several entry points, which Vitest covers.
- A tool stopped elsewhere with pushed events on, as above.
- What a Starting tool's View button and display page show. The display page test reads only the page's state attribute and that nothing is framed yet.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- The Integration Selenium job starts Galaxy six more times, once per new test class, and two tests wait on a real job: up to 45 seconds for its entry point and 30 for a poll, scaled by CI's timeout multiplier.
- The four existing SSE test files change base class. Their settings, waits and assertions are the ones they had; all four pass on the fork under Playwright ([run](https://github.com/jmchilton/galaxy/actions/runs/53041609916)).
- `navigates_galaxy.py` and `navigation.yml` are shared with every browser test. The changes only add helpers and selectors. The fork's Playwright job is green ([run](https://github.com/jmchilton/galaxy/actions/runs/53041609857)), and a manual run of the weekly Selenium job passed 308 tests ([run](https://github.com/jmchilton/galaxy/actions/runs/53041775254)); its one failure, `test_build_paired_list_swapped`, is in a file this PR does not change, fails without it and is fixed on `release_26.2` by 🔀 #25634.
- The new tests have no Selenium backend run on CI; the evidence is the local run above.
- The new page helpers find nothing on a Galaxy server without the new attributes.
- The list's status cell gains an `id` (`status-<entry point id>`), beside the `stop-`, `link-` and `external-link-` ids its row already had.

</details>

<details><summary>Risk Review Advice</summary>

The client diff is the part a user could ever notice, so it is worth reading whole: about fifty lines in `InteractiveToolsPanel.vue`, `InteractiveTools.vue`, `InteractiveToolFrame.vue`, `ToolEntryPoints.vue`, `ContentOptions.vue` and `DatasetView.vue`. `ToolEntryPoints.vue` adds a `state` field to the object it already passes to the card as its title icon; the card reads only the icon's own fields.

For the tests, the stubs in `_base_interactive_tools.py` decide how close a stubbed tool is to a launched one, and `_live_update()`, there and overridden in `test_interactive_tools_panel.py`, decides what counts as the page updating on its own.

</details>

## Context

Follows the sibling test PRs 🔀 #25627 and 🔀 #25628, and tests the Explore tab added by 🔀 #24681. Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), where the first two panel tests were written to cover what its `gxui` CLI drives; the CLI is not in this PR. Alternative kept on 🌿[selenium_interactive_tool_tests_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_interactive_tool_tests_alt_original_scope) - the extraction alone: the stubs, the panel selectors and those two tests, with a `data-state` attribute that picks up Galaxy's history state colors. Alternative kept on 🌿[selenium_interactive_tool_tests_alt_first_expansion](https://github.com/jmchilton/galaxy/tree/selenium_interactive_tool_tests_alt_first_expansion) - an earlier state with twelve tests of the panel, the list, a stopped tool's display page and the history item, before the launch from the tool form, the Explore tab, the display page's changes, the two entry point job and the command palette. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A developer gets a timeout naming the `navigation.yml` selector or the `_wait_on` message, plus the framework's screenshot and DOM dump; two helper asserts say less than they could.
  <details>

  - Every wait goes through a named component (`interactive_tools.panel.active_tool.running`, `interactive_tools.list.starting`, `interactive_tools.card.active`), so a timeout names what was missing.
  - Custom waits carry messages: "the center frame to show interactive tool [name]", "an entry point of interactivetool_output_and_sleep", "the page to open a window", "window.__galaxy_sse_last_event_ts advanced past baseline".
  - `_live_update` fails with "The page was reloaded".
  - `@selenium_test` writes the last screenshot, DOM and browser logs on failure; the tests also take 17 named screenshots along the way.
  - Asserts in the `test_*.py` files are rewritten by pytest, so `assert "0 active" in card.counter.wait_for_text()` shows the text found.
  - Weak spots, both in `_base_interactive_tools.py`, which pytest does not rewrite (it is neither `test_*.py` nor a conftest, and nothing calls `register_assert_rewrite`):
    - `_assert_stopped`: `assert entry_point.id not in running_ids` has no message, so the failure is a bare `AssertionError` with only the source line.
    - `_assert_entry_point_address`: the message is the address alone; the expected `//<id>-` or `/ep/<id>/` is not shown.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
  <details>

  18 files: six Vue components, `navigation.yml`, `navigates_galaxy.py` and ten files under `test/integration_selenium`. No generated files (no schema, lock or built client output).

  Every change under `client/src/components` adds an attribute tests select on, or the value feeding one:

  | File | Change | Used by |
  |---|---|---|
  | `DatasetView.vue` | `data-description="dataset explore tab"` | `dataset_view.explore_tab` |
  | `ContentOptions.vue` | `data-description="stop interactive tool"` | `history_panel.item.stop_interactive_tool_button` |
  | `InteractiveToolFrame.vue` | `entryPointState` computed feeding `:data-entry-point-state` on the root; `data-description` on the error alert | `frame.starting`, `frame.error` |
  | `InteractiveTools.vue` | `data-description` on the two empty-table messages; `:id="status-<id>"` and `data-entry-point-state` on the status span | `list.no_active_tools`, `list.no_matching_tools`, `list.running`, `list.starting` |
  | `InteractiveToolsPanel.vue` | `data-entry-point-name`, `data-entry-point-state`, three `data-description`, `data-tool-id` | `panel.active_tool.*`, `panel.no_matching_tools`, `panel.tool` |
  | `ToolEntryPoints.vue` | a `state` field on `currentStatus`, bound as `:data-entry-point-card-state` | `card.starting`, `card.active` |

  Checked for anything a user could see or existing code selects on:

  - No SCSS, CSS, TS or JS in `client/src` selects on `data-entry-point-*`, `#status-`, or these `data-description` values; the only hits are the components themselves and `navigation.yml`.
  - `data-tool-id` on the panel's `button.tool-item` does not match the existing selectors on that attribute, which all require `a.tool-link`, `.title-link` or `.job-filter-link-tool-id`.
  - `GCard` reads `titleIcon` field by field (`class`, `icon`, `title`, `size`), so the extra `state` key is not rendered.
  - The text reflowed onto new lines in `InteractiveTools.vue` renders the same under Vue's whitespace condensing.
  - The new computed in `InteractiveToolFrame.vue` only reads `loading` and `entryPoint`.
  - No stock tour uses a touched selector.

  Values with no selector yet: the card states `waiting`, `none` and `multiple`, and the frame's `running`. Selectors no test uses: `interactive_tools.card._` and `dataset_view.explore._`.
  </details>
- [x] Are unit tests not just testing the literal implementation? Yes: no unit tests; the 20 browser tests assert what a user sees and check the server through the API.
  <details>

  - Assertions are on visible text and state ("Running", "Starting", "0 active", "1 active", "not found", the activity count), on where links and the frame point, on the address bar, and on `GET entry_points?running=true` after each stop.
  - The stubs set up server state (a job and entry point rows, `configure_entry_points`); the pages are driven by clicks and typing.
  - `_live_update` checks the page was not reloaded, and the SSE variant checks a pushed event arrived, which is behavior rather than implementation.
  - Two places lean on the implementation, both for timing: `_live_update` in the panel tests waits for the launch list because the panel refetches after it loads, and `_record_window_open` replaces `window.open` because a stubbed tool has no server.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes: two leading refactor-only commits, then the new helpers, then the selectors, then one test per commit.
  <details>

  1. `522abf50864` moves the SSE settings and waits of four existing test files into `_base_sse.py`; no new test, no client file.
  2. `d1dd99c9998` moves `test_entry_point_sse.py`'s stub into `_base_interactive_tools.py`. It also changes the stub's return type to `EntryPointHandle` and drops the unused `tool_port` parameter, as `baseline_refactor.md` records.
  3. `743e24576f6` adds the new helpers, touching only `_base_interactive_tools.py`.
  4. `01bab9ca31f` holds all client, `navigation.yml` and `navigates_galaxy.py` changes.
  5. The other 21 commits each touch one new test file.
  </details>
- [x] Are the comments free of excess archeology? Yes.
  <details>

  Read every comment and docstring the diff adds in Python, YAML and Vue. None describes an earlier version of the branch, a previous implementation or a bug. Closest calls, all describing the current product or test:

  - `test_interactive_tools_history.py`: "The stop button stood in for Delete ... Delete is back now" is the UI sequence the test walks through.
  - `test_interactive_tools_pages.py`: "By its address this time" contrasts with the neighbouring test that opens the list from the activity.
  - `test_entry_point_sse.py`: the `App.vue` comment is `dev`'s, moved above the class and reworded for the two bases.

  One comment is incomplete rather than archeological: `navigation.yml` says `frame.error` is "Shown in place of the frame when the tool is not among the user's active ones", but the same alert reports a failed request, as the test using it notes.
  </details>
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
  <details>

  No comment mentions either incubating product bug. The stopped-elsewhere and sibling tests sit in the polling-only class with no note of why they are not in the class the SSE run inherits, so that reason has to be in the PR description.
  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_interactive_tool_tests/pr_checklist/). Run via Claude Fable 5.2 at medium effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as implemented: no third expansion and no contraction.</summary>

The scope is two tests extracted from `galaxy_ui_driver` plus two expansions. Every remaining candidate is already covered by Vitest, needs a new test tool and another real job, or waits on a product bug. The command palette and Explore tab tests belong here because both features only render with `interactivetools_enable`, which only this PR's base class sets. The report lists five ways to split the commits and recommends none; the cheapest is the SSE base class commit on its own. Its commit ids predate the last rebase.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_interactive_tool_tests/scope_evaluation/). Run via Claude Fable 5.2; effort inherited from the coordinating session.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>One structural problem, the placement of the later tests, was found and fixed.</summary>

A history class held two unrelated groups of tests with no helper in common; the launch and Explore tab tests moved to `test_interactive_tools_launch.py`. A file named for the list held display page and palette tests and became `test_interactive_tools_pages.py`. Not acted on: a class of its own for the display page or the palette test, which would each cost a Galaxy start for a name, and helpers for two-line sequences used twice.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_interactive_tool_tests/thermo_nuclear_review/). Run via Claude Fable 5.2; effort inherited from the coordinating session.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Every test fails without the behavior it covers; one test was strengthened and none dropped.</summary>

The launch test now also checks the card after the stop. Red checks: the second tool test fails with the store's refresh reverted, the live update tests fail with polling off, and the Explore tab test fails at its last assertion with the prefill disabled. The two tests that launch a real job were read for races: without a container nothing routes the port, so Starting cannot be overtaken, and each job is stopped or cancelled with its history. Not covered: the card's grid for several entry points and a tool stopped elsewhere under pushed events.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_interactive_tool_tests/test_challenges_debrief/). Run via Claude Fable 5.2; effort inherited from the coordinating session.

</details>

### ✅ Second Frontier Model Review

<details><summary>Seven findings; two fixed in the shared panel helpers, five left with reasons.</summary>

Fixed: `interactive_tools_panel_open_tool` could return the previous tool's frame address and now waits for the chosen tool's, and `interactive_tools_activity_wait_for_count` allows for the badge stopping at 99. Left: the panel's own first request can deliver a change in the live update tests, a narrow window that can only let a test pass; the launch test does not check that the job's process ends; the SSE wait accepts any event type and uses `wait_on`, both as on `dev`; and the helpers find nothing on servers without the new attributes.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_interactive_tool_tests/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Two commits that only rework <code>dev</code>'s SSE tests lead, ahead of the commit that adds the new stubs.</summary>

The first moves all four SSE test files onto `BaseSSESeleniumIntegration`. The second moves `test_entry_point_sse.py`'s job and entry point setup into `_base_interactive_tools.py`; the stub does what it did, but returns a handle in place of a pair of ids and loses an unused parameter. `test_entry_point_sse.py` passes at each of the two commits and at the head.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_interactive_tool_tests/baseline_refactor/). Run via Claude Fable 5.2; effort inherited from the coordinating session.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] This is a refactoring of components with existing test coverage.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
