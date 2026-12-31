Run via Claude Fable 5.2 at medium effort.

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
