# Re-scope debrief

The first scope evaluation ([`earlier_drafts/1/scope_evaluation.md`](earlier_drafts/1/scope_evaluation.md)) recommended expanding from two tests to thirteen, all on the existing database stubs. John allowed expansions of this kind in advance, so I made it without parking. The branch is on the `jmchilton` remote at `ef66015b8fd`, 15 commits on `dev` at `16190f537e1`; the pure extraction is kept as `selenium_interactive_tool_tests_alt_original_scope` (`74dbd0e3199`, [`alts/original_scope.md`](alts/original_scope.md)).

## What the expansion added

Eleven tests, one commit each, after the two helper commits:

- **Activity panel:** a tool going from Starting to Running, a tool stopped elsewhere leaving the list, the Activity Bar's count, opening a tool in the center frame, and the launch list with its search.
- **List page:** Running status with its new-tab link and stop button, and the search.
- **Display page:** the error shown for a tool that has stopped.
- **History panel:** stopping a tool from its output dataset, and the dataset's View button opening the tool.
- **SSE:** a class that reruns the two live update tests (second tool, Starting to Running) with `enable_sse_updates`, and checks a pushed event came with each change.

Supporting changes:

- **Stubs** (`_base_interactive_tools.py`): an output dataset for the stubbed job, a stop through the API, a page-reload check, a `window.open` recorder, and `SSEUpdatesMixin` with the SSE settings and waits that `test_entry_point_sse.py` had.
- **Selectors and helpers:** the `interactive_tools` group now covers the activity count, panel, frame and list; `history_panel.content_item` gains the stop button. Panel helpers are named `interactive_tools_panel_*`.
- **Inert attributes** on four components: `InteractiveToolsPanel.vue`, `InteractiveTools.vue`, `InteractiveToolFrame.vue` and `ContentOptions.vue`.

## Choices

- **`data-entry-point-state`, not `data-state`.** The review found that Galaxy styles every `[data-state="running"]` globally, so the first name changed how a Running tool looked.
- **The display test records `window.open`.** A stubbed tool's address is a subdomain of an IP and opens no tab, so the test replaces `window.open` on the page and checks the address asked for.
- **The live update tests are a mixin** used by a polling class and an SSE class, so each runs twice.
- **Left out, as the evaluation advised:** the tool form's entry point card after a real submission (needs a container runtime), stub-based API tests, a failed stop (no way to force one), and the activity being hidden when Interactive Tools is off (Vitest covers it, and it sits next to the Activity Bar group).

## Product bug found, not fixed

[`sse_entry_points_stale_after_stop`](../../../issues_incubator/incubating/sse_entry_points_stale_after_stop/index.md): with `enable_sse_updates`, a tool stopped elsewhere stays listed until reload, because only `configure_entry_points` pushes `entry_point_update`. A test of it failed under SSE and passes under polling; only the polling version is on the branch.

Other observations from code reading, not run: a failed stop from the panel or the history item shows no message (the list page does), and the display page of a Starting tool shows the danger alert "No URL available for this interactive tool."

## Checks

| Check | Result |
|---|---|
| The four test files (16 tests), Playwright, final tree | 16 passed |
| The same under Selenium, before the review fixes | 16 passed |
| Vitest for `InteractiveToolsPanel`, `InteractiveTools` and `History/Content` | 103 passed |
| ruff, black, isort, prettier | clean |

The Selenium pass has to be repeated after hardening; the review fixes changed an attribute name, helper names and three tests.

## Review

[`subagents/rescope_review.md`](subagents/rescope_review.md): six findings, all acted on.
