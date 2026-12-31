Run via Claude Fable 5.2; effort inherited from the coordinating session.

# Second scope expansion: implementation

Candidates 1 to 6 of `earlier_drafts/2/scope_evaluation.md` are implemented as eight new tests, one per commit, in the three existing test files. No new test class was added, so CI starts no extra Galaxy. The launch spike worked on the first run. The branch is 24 commits on `origin/dev`, head `e7ae770816a`, not pushed. Candidate 7 (API tests) was not done, as instructed.

On Playwright at the final head, one run per file: panel 10 passed, list 7 passed, history 5 passed, and `test_entry_point_sse.py` (which shares the changed base class) 2 passed. While iterating, the palette test failed once on a wrong section id (`running` in place of `interactiveTools:running`); nothing else failed.

## What was added

| # | Test | Class | Commit |
|---|---|---|---|
| 1 | `test_interactive_tool_launched_from_tool_form` | history | `f0cf77dcc36` |
| 1 | `test_launched_interactive_tool_card_links_to_list` | history | `01b2e74ca25` |
| 2 | `test_interactive_tools_list_starting_then_running` | list | `e0970aff7b4` |
| 3 | `test_dataset_explore_tab_lists_interactive_tools` | history | `3597e1129b4` |
| 4 | `test_interactive_tool_display_starting_then_running` | list | `5d1d5610a55` |
| 4 | `test_interactive_tool_display_of_tool_stopped_from_panel` | list | `4ce87155d6f` |
| 5 | `test_interactive_tools_panel_stop_ends_sibling_entry_point` | panel (polling) | `bf8e6a399e2` |
| 6 | `test_command_palette_lists_interactive_tools` | list | `ade1d656e45` |

"Run the Interactive Tools panel's live update tests under SSE too" is still last (`e7ae770816a`).

### Candidate 1: launch through the tool form

- **Spike.** `interactivetool_output_and_sleep` runs under the integration suite's local runner, the job stays running, and Galaxy creates the entry point at job preparation. The whole test took about 70 seconds alone, most of it Galaxy's start.
- **Launch test.** Opens the tool from the panel's launch list, sets `sleep_time` to 300 and runs it. The card shows the Starting state with "0 active" and no open action, and the panel lists the tool as Starting. After the port routing is stubbed, the card is active with "1 active" and an "Open Sleeping IT" link whose address is the entry point's path. The stop button on the output dataset (hid 1, really `running`) ends the tool in the panel and the API.
- **Second test.** The card's "All Interactive Tools" action routes to the list page, which shows the launched tool as Starting.
- **Cleanup.** Both tests run inside `_launched_tool_stopped_after()`, which cancels the history's active jobs through the jobs API in a `finally`. I chose the jobs API over the entry points API because it also covers a failure before the entry point exists.
- **Not asserted**, per the plan: the card's first "Waiting" state, the dataset's state after the stop, the card's final state, and the View button of a Starting tool.

### Candidate 2: list page, Starting to Running

Opens `/interactivetool_entry_points/list` by address with one Starting and one Running tool. Checks the Starting status, that it has no new tab link, and that searching "Starting" keeps only that row. After configuring, the row turns Running and gets its link, inside `_live_update()` so a reload fails the test.

### Candidate 3: Explore tab

Uploads two tabular datasets and opens the first one's view, then the Explore tab. `interactivetool_tabular_input` is listed as a direct match, `interactivetool_simple` is absent, and `interactivetool_any_input` is hidden until the General-purpose group is expanded. A search with no hit shows the no-match message, and a search for the tabular tool drops the generic one. Clicking the tabular tool opens its form with hid 1 selected. The second dataset is there because the form would pick the newest one (hid 2) by default, which would make the prefill check pass with no prefill.

### Candidate 4: display page

- **Starting to Running.** Opens the display address of an unconfigured stub, waits for `frame.no_url` as the state marker with no frame, then configures and waits for the frame with the entry point's address, inside `_live_update()`.
- **Stopped from the panel.** Opens a Running tool from the panel, stops it with the panel's stop button, and waits for the frame to be gone.
- Neither test asserts the alert's wording or kind, `frame.error`, or the address.

### Candidate 5: two entry points

One test in the polling panel class. A job gets a second entry point; both show Running, each with its own new tab address. Stopping the first from the panel makes the sibling leave within a poll, and the API lists neither. The optional history item test was not written (see "Dropped").

### Candidate 6: command palette

Came cheaply: no new selector or helper, and it uses only the existing `command_palette_*` helpers that `test_command_palette.py` runs on both backends. Typing `it:` gives the "Interactive tools" badge, the running stub in the `interactiveTools:running` section and `interactivetool_simple` in `interactiveTools:available`. Choosing the running tool shows its frame on its display address. Checked on Playwright only, like everything else here.

## Helper, selector and attribute changes

Folded into the existing helper commits by fixup and autosquash; no conflicts, so no rebuild by script.

- **`_base_interactive_tools.py`** (stubs commit `cd8a857540b`, message extended):
  - `StubbedEntryPoint` has a `requires_domain` field, and `_assert_entry_point_address` checks the path form (`/ep/<id>/`) when it is false.
  - `_create_sibling_entry_point(entry_point)` adds a second entry point to a stub's job. Each entry point of a job gets its own `tool_port`, so `_configure_entry_points` routes all of them.
  - `_launched_entry_point(tool_id)` waits for the entry point Galaxy created for the current history's job and returns it as a `StubbedEntryPoint`.
  - `_launched_tool_stopped_after()` is the cleanup context manager.
  - `_live_update()` moved here from the panel base class as the plain "no reload" guard. The panel base class overrides it to wait for the launch list first, and the SSE class still wraps that.
- **`navigation.yml`** (selectors commit `0de8baeda77`, message extended): `interactive_tools.frame.no_url`, `interactive_tools.list.starting`, a new `interactive_tools.card` group, `dataset_view.explore_tab` and a `dataset_view.explore` group.
- **`ToolEntryPoints.vue`**: one inert attribute, `data-entry-point-card-state` (`waiting`, `none`, `starting`, `active`, `multiple`), on the card. The value is a new `state` key on the objects the existing `currentStatus` computed returns. `client/src/style` has no rule on that attribute name. The badge and actions are matched by id prefix, since `GCard` appends a generated id.
- `navigates_galaxy.py` did not change.

## Dropped

- **Candidate 5's history item test.** Optional in the plan. With "which entry point View opens" excluded, what is left is the server rule the panel test already pins.
- **The palette's Stop action.** The plan made it conditional on a control that behaves the same on both backends; I did not try it.
- **The card's grid for several entry points.** Needs a new container-free test tool with two entry points, as the plan says.

## Bug-like behavior observed

None looks security-relevant.

1. **View on the output of a Starting tool opens a blank tab. Confirmed in a browser.** During the spike I recorded `window.open` and clicked the display button of the launched tool's output dataset before the port was routed. The page called `window.open(null, "_blank")` (the undefined target reads back as null through JSON). The cause is `onDisplay` in `client/src/components/History/Content/ContentItem.vue`: it opens `entryPointsForHda[0]?.target` whenever the dataset has an entry point, and a Starting one has no target. The display button is present and enabled in that state.
2. **The display page shows "No URL available for this interactive tool." for a Starting tool. Confirmed** in that the test waits on that element (`data-description="interactive tool frame no url"`, a danger alert in `InteractiveToolFrame.vue`). For a tool stopped while displayed I confirmed only that the frame goes away; that the same alert then shows comes from reading the code (`error` is only set in `onMounted`), not from observation.
3. **Stopping one entry point leaves the sibling listed until the next poll.** The server marks only the stopped entry point deleted and stops the job; the sibling drops out of `GET /api/entry_points?running=true` because its job is no longer active. The panel removes only the stopped row at once. This is the behavior the new test waits out, and the already recorded SSE staleness means the sibling stays under SSE.
4. **The activity count is entry points, not tools.** Not looked at further; nothing here asserts it for a two entry point job.

## Checks

| Check | Result |
|---|---|
| ruff and black at each of the 24 commits (`git rebase --exec`) | clean |
| isort, black, ruff on `test/integration_selenium` and `lib/galaxy/selenium` at head | clean |
| mypy the CI way on the base, panel, list, history and entry point SSE files | no errors in those files; the 5 known ones in `driver_factory.py` and `notification.py` remain |
| prettier on `ToolEntryPoints.vue` and `navigation.yml` | clean |
| vitest `src/components/ToolEntryPoints` | 12 passed |
| One test added per new commit | checked from each commit's diff |
| `git merge-tree --write-tree HEAD jmchilton/selenium_tool_form_tests` | one conflict, in `navigation.yml`, the same `tool_form` `parameter_data_input_*` block as before; none in the new hunks |

No Selenium pass, as instructed.

## Decisions left

- **`StubbedEntryPoint` also describes a launched tool's entry point.** I kept one class and reworded its docstring (the port routing is stubbed in both cases) to avoid renaming it across every test commit. Say if you want a neutral name.
- **The launch tests live in the history class** and the palette test in the list class, to avoid new Galaxy starts. The history class's docstring was widened. Say if you would rather pay for separate classes.
- **Cleanup cancels jobs, not entry points.** See candidate 1.
- **Two issues to record**, if you agree: observation 1, and observation 2 (both display page states in one issue).
