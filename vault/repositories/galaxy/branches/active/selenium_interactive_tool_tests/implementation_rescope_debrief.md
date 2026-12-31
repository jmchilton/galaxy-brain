# Re-scope debrief

The branch has been expanded twice, each time on a scope evaluation's recommendation and under John's standing allowance for this branch (2026-12-30), so neither expansion parked for a decision. It is on the `jmchilton` remote at `19a51e08f44`: 24 commits on `dev` at `83f14d24a3d`, three of helpers and 21 of one test each.

| State | Branch | Tests |
|---|---|---|
| Pure extraction | `selenium_interactive_tool_tests_alt_original_scope` ([note](alts/original_scope.md)) | 2 |
| First expansion, hardened | `selenium_interactive_tool_tests_alt_first_expansion` ([note](alts/first_expansion.md)) | 13 |
| Second expansion | `selenium_interactive_tool_tests` | 21 |

The first expansion's debrief and review are in [`earlier_drafts/1/`](earlier_drafts/1/implementation_rescope_debrief.md); its hardening round is in [`earlier_drafts/2/`](earlier_drafts/2/).

## What the second expansion added

Eight tests, following [`earlier_drafts/2/scope_evaluation.md`](earlier_drafts/2/scope_evaluation.md):

- **A real launch.** `interactivetool_output_and_sleep` needs no container, so one test submits it from the tool form and follows its card from Starting to active, then stops it from its output dataset. A second checks the card's link to the list of active tools.
- **List page:** a Starting tool becoming Running without a reload.
- **Dataset view:** the Explore tab lists the interactive tools that take the dataset, and opens one with the dataset filled in.
- **Display page:** the frame appears when a Starting tool becomes active, and goes away when the tool is stopped from the panel.
- **Two entry points on one job:** stopping one ends the other.
- **Command palette:** the `it:` scope lists running and available tools and opens a running one.

Supporting changes:

- **Helpers** (`_base_interactive_tools.py`): `EntryPointHandle` describes a stubbed or a launched entry point; a second entry point can be added to a stubbed job; the no-reload guard `_live_update()` is shared by all three files.
- **Selectors:** `frame.starting` (first added as `frame.no_url`, renamed by the polish), `list.starting`, an `interactive_tools.card` group and `dataset_view.explore`.
- **One more inert attribute:** `data-entry-point-card-state` on the tool form's entry point card.

No test class was added, so CI starts no more Galaxy instances than after the first expansion.

## Choices

- **The launch tests rely on `@managed_history` for cleanup**, which cancels the history's jobs.
- **The two-entry-point test runs under polling only.** Under SSE the sibling stays listed, which is the bug recorded earlier.
- **Left out:** the card's grid for several entry points (needs a new test tool), the palette's Stop action, and API tests on the stubs, which fit a branch of their own.

## Product bugs found, not fixed

- [`starting_interactive_tool_no_target_ui`](../../../issues_incubator/incubating/starting_interactive_tool_no_target_ui/index.md), new: the View button on a Starting tool's dataset opens a blank tab (seen in a browser), and the display page shows a danger alert while the tool is Starting. The tests avoid asserting either.
- [`sse_entry_points_stale_after_stop`](../../../issues_incubator/incubating/sse_entry_points_stale_after_stop/index.md), from the first expansion.

## Checks

| Check | Result |
|---|---|
| Panel, list, history and entry point SSE files, Playwright, before the rebase onto today's `dev` | 10, 7, 5 and 2 passed |
| Vitest for `ToolEntryPoints` | 12 passed |
| ruff and black at every commit; isort, prettier, eslint at the head | clean |
| mypy, as CI runs it | no errors in the branch's files |
| Merge with `selenium_tool_form_tests` | one conflict, in `navigation.yml`'s `tool_form` lines, from that branch being behind `dev` |

Not run yet: Selenium on anything added since the first expansion, and the tests after the rebase. Both are part of the hardening round that follows.

## Review

[`subagents/rescope_review.md`](subagents/rescope_review.md): six findings, all acted on but one nit.
