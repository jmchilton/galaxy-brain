Run via Claude Fable 5.2; effort inherited from the coordinating session.

# Thermo-nuclear code quality review

The review of `abd340b0fa3` found one structural problem, the placement of the second expansion's tests, and I fixed it: the history class is split in two and the list file is renamed for what it holds. Nothing else changed in the final tree; the helpers, selectors, client attributes and test bodies are as they were. The branch is 25 commits (one more helper commit, from the baseline refactor round), still one test per commit with the SSE commit last. The new head is `1f665297e92`, not pushed.

## Acted on

- **`TestInteractiveToolsHistorySeleniumIntegration` held two unrelated groups of tests.** It had two helpers with no caller in common: one stubs a running tool onto a dataset, the other launches a real job from the tool form. The two launch tests and the Explore tab test are now in `test_interactive_tools_launch.py` as `TestInteractiveToolsLaunchSeleniumIntegration`. The history file is back to its two history item tests and its one-line docstring. This adds one Galaxy start on CI.
- **`test_interactive_tools_list.py` held four tests that are not about the list.** Its own docstring already called the class "the center panel's pages". The file is now `test_interactive_tools_pages.py` and the class `TestInteractiveToolsPagesSeleniumIntegration`. No Galaxy start added.
- **`_open_list` had no return annotation**; it has one now.

## Not acted on

- **A class of its own for the display page tests.** The list page and the display page are the two routes under `interactivetool_entry_points/`, and one truthful name covers both, so a split would cost a Galaxy start for a file name only. The history split was different: no one name fits a stubbed dataset and a real launch.
- **The command palette test stays in the pages class.** It fits no file exactly, and a class of its own would start a Galaxy for one test. It ends on the display page, so it is nearest there. Say if you would rather pay for the separate class.
- **The click and wait on a history item's stop button appears twice**, now in two files. A `NavigatesGalaxy` helper for two lines used twice would be a thin wrapper.
- **Reading a link's `href` or a frame's `src` and passing it to `_assert_entry_point_address` appears seven times.** Each site reads a different element with a different wait, so a helper would only save the `get_attribute` call.
- **`_create_sibling_entry_point` then `_configure_entry_points(stopped)` reads as if only one entry point were configured.** A creator that returns several handles would mean a second creator or a list return for every caller. The docstring says the job's entry points are all configured.
- **`_launched_entry_point` reads the database and rolls the session back between polls.** The entry points API does not return `requires_domain`, which the address check needs, so the API cannot replace it.
- **`_launched_entry_point` sits in the base with one caller.** Same choice as the window recorder in the earlier round.
- **`card._` and `explore._` selectors have no user.** Root selectors are the convention in `navigation.yml`.
- **The card's status attribute says `active` where the panel and list say `running`.** It is a different attribute (`data-entry-point-card-state`) for the card's own five states, which follow the card's wording.
- Points settled in [`earlier_drafts/2/thermo_nuclear_review.md`](earlier_drafts/2/thermo_nuclear_review.md) were not raised again.

## What changed per commit

| Commit | Change |
|---|---|
| `522abf50864`, `d1dd99c9998`, `743e24576f6` | the two leading commits became three; see [`baseline_refactor.md`](baseline_refactor.md) |
| `01bab9ca31f` selectors and helpers | unchanged |
| the seven panel test commits, the sibling test and the SSE commit | unchanged |
| the seven former list test commits | same tests, in `test_interactive_tools_pages.py` under the new class name |
| `df2497134ec`, `45ad1f8330b` history item tests | unchanged |
| `3b984d59f15` launch from the tool form | creates `test_interactive_tools_launch.py` with the class, `_launch_sleeping_tool` and the test |
| `ab5bb8bfbcf` card links to list, `2051dc42cee` Explore tab | each adds its test to the launch file |

I rebuilt the history with a script from the old commits' own file versions, keeping each message, author and date. The old head is kept locally as `refs/backup/pre_thermo3`.

## Checks

| Check | Result |
|---|---|
| Pages, history, launch and entry point SSE files, Playwright, one run at the head | 14 passed (7, 2, 3, 2) |
| Tree at the head against the old head | differs only in the three test files above |
| ruff, black and isort on the test files and `navigates_galaxy.py` at each of the 25 commits | clean |
| mypy the CI way on the base files, the four `test_interactive_tools_*` files and `test_entry_point_sse.py` | no errors in those files (5 elsewhere, as before) |

The panel file was not rerun: its content at every commit is unchanged. No client file changed, so prettier and eslint were not run. No Selenium pass, as instructed.

The Playwright runs went through `run.sh` one at a time, but the harness ran them as background tasks, because a run can outlast its ten minute limit for a foreground command. Nothing else was started while one was running.

<details>
<summary>Details</summary>

Findings as reviewed at `abd340b0fa3`, most serious first.

1. **Structural: the second expansion put tests where a class already existed, not where they belong.** The history class's docstring listed three subjects, and the class carried two helper clusters (`_create_running_tool_with_output`; `_launch_sleeping_tool` with `SLEEPING_TOOL_ID`) used by disjoint tests, with helpers and tests interleaved. The list class's docstring named pages and a palette under a class named for the list. A docstring that explains why the name does not fit is the sign. Remedy: split where no name fits both groups, rename where one does. Fixed.

2. **The leading stubs commit mixed three things**: moving `test_entry_point_sse.py` onto the SSE base, moving its stubs to a base class, and adding new helpers. Handled in the baseline refactor round.

3. **Small duplications in test bodies** (history stop, address reads, `home()` then `interactive_tools_panel_open()`). Each is two canonical helper calls; see "Not acted on".

4. **`_configure_entry_points` takes one handle and configures the whole job.** See "Not acted on".

Checked and found fine:

- **`EntryPointHandle`** earns its four fields. `requires_domain` is needed because the launched tool's entry point is served on a path and the stubs on a host of their own.
- **`_add_entry_point` and `_handle_of`** each have two callers and remove a copy.
- **`_live_update()`** has three layers (reload guard, the panel's wait for its launch list, the SSE event check). Each is one concern, and they compose through `super()`.
- **The Vue changes** add attributes, one computed value for an attribute and one field on a status object. No branch or behavior was added, and nothing is named `data-state`.
- **File sizes.** The four test files are 51 to 178 lines. `navigates_galaxy.py` grows by 50.
- **The sibling test** stays out of the live updates class, so the SSE class does not inherit it.
- No security findings.

</details>
