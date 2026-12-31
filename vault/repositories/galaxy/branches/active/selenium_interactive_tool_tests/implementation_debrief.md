# Implementation debrief: `selenium_interactive_tool_tests`

**STATUS: READY**

Browser tests for every page that shows interactive tools, extracted from `galaxy_ui_driver` and expanded twice. Head `1f665297e92`, 25 commits on `dev` (`83f14d24a3d`), pushed to `jmchilton`. No PR opened.

## What the branch holds

- **Helpers, four commits.** A shared SSE base class for four existing test files, the entry point stubs moved out of `test_entry_point_sse.py` into `_base_interactive_tools.py` and extended, and the `interactive_tools` selectors with their `navigates_galaxy.py` helpers.
- **Tests, one per commit.** 20 test methods in four new files; the two live update tests are collected a second time under SSE by the last commit, so 22 tests run.
  - `test_interactive_tools_panel.py` (8): Running status and stop, second tool without reload, Starting to Running, tool stopped elsewhere, activity count, opening in the center panel, launch list and search, sibling entry point.
  - `test_interactive_tools_pages.py` (7): list of active tools (stop, search, Starting to Running), display page in three states, command palette scope.
  - `test_interactive_tools_history.py` (2): stop and open from the history item.
  - `test_interactive_tools_launch.py` (3): a real launch from the tool form, its card's link, the dataset view's Explore tab.
- **Client changes.** Six Vue components get inert attributes only (`data-description`, `data-entry-point-state`, `data-entry-point-card-state`), about 50 lines. No behavior change.

Size: 18 files, 903 lines added, 169 removed.

## Choices

- **Stubs, not Docker.** Most tests insert a job and entry point rows, as `test_entry_point_sse.py` already did. Three tests launch `interactivetool_output_and_sleep` for real under the local runner; its entry point stays Starting until the test configures it.
- **`data-entry-point-state`, not `data-state`.** Global SCSS styles `[data-state=...]`, so the extracted attribute changed how rows looked. The original-scope alt branch still has that flaw.
- **Real base classes, not mixins.** CI's mypy rejected the untyped mixins.
- **Dev wins.** The branch adapts to dev's `navigates_galaxy.py` and `navigation.yml`; nothing gxui-only came across.
- **Two tests run under polling only**, because of the SSE bug below.

## Scope

John's 2026-12-30 note allowed expansions without parking. Three states exist:

| State | Tests | Where |
|---|---|---|
| Original extraction | 2 | `selenium_interactive_tool_tests_alt_original_scope` |
| First expansion | 13 | `selenium_interactive_tool_tests_alt_first_expansion` |
| Second expansion (final) | 20 | `selenium_interactive_tool_tests` |

The third scope evaluation recommended keeping this scope. See [scope_evaluation.md](scope_evaluation.md), which also lists ways to split the branch if one PR is too long; its commit ids predate the last rebase, so match by subject. The cheapest split is the SSE base class commit on its own.

## Checks on the final head

| Check | Result |
|---|---|
| Fork CI, Integration Selenium (Playwright backend) | Green; all 22 new tests and both `test_entry_point_sse.py` tests passed. [Run](https://github.com/jmchilton/galaxy/actions/runs/53041609916) |
| Fork CI, Playwright tests | Green. [Run](https://github.com/jmchilton/galaxy/actions/runs/53041609857) |
| Fork CI, 'Selenium tests' (dispatched) | 308 passed, 1 failed: `test_build_paired_list_swapped`. [Run](https://github.com/jmchilton/galaxy/actions/runs/53041775254) |
| Fork CI, the rest | Green: both lintings, unit, API, framework, packages, docs and the others. macOS startup was cancelled; the fork has no runner. |
| Local Selenium backend | The four new files and the four SSE files: 27 passed, 1 skipped (a Playwright-only reconnect test). |
| Local Playwright | All new tests passed, split by file. |
| Red checks | Second-tool test fails with the store fix reverted; live update tests fail with polling off; the Explore test fails with prefill off. |
| Lint and types | `make format` clean; ruff, black and isort clean at each commit; mypy the CI way shows nothing in branch files; prettier and eslint clean. |
| Client unit tests | Touched components' vitest files pass. |
| Stock tours | None uses a touched selector. |

**The one Selenium failure is not from this branch.** The fix (#25634, merged to `release_26.2`) is not yet in the base `dev` commit, the branch touches no collection builder or upload code, and the sibling branches' fork runs fail the same single test. The latest upstream scheduled run on `dev` (2026-12-29) passed that shard, so the failure is not constant there.

The new tests live in `test/integration_selenium`, which CI runs on Playwright only. The local pass is the only Selenium-backend evidence for them.

## Merging beside `selenium_tool_form_tests`

`git merge-tree` shows one conflict, in `navigation.yml`'s `tool_form parameter_data_input_*` lines. It comes from the sibling being behind `dev`, not from this branch's hunks, and goes away when the sibling rebases.

## Product bugs found, not fixed

- [SSE: entry points stay listed after a stop](../../../issues_incubator/incubating/sse_entry_points_stale_after_stop/index.md). The stopped-elsewhere tests run under polling only because of it.
- [A Starting tool's View button opens a blank tab](../../../issues_incubator/incubating/starting_interactive_tool_no_target_ui/index.md), and its display page shows a danger alert.

Smaller observations, not filed:

- A failed stop is silent in the panel and on the history item.
- The activity's count is per entry point, not per tool.
- The Integration Selenium workflow sets `GALAXY_CONFIG_OVERRIDE_ENABLE_SSE_ENTRY_POINT_UPDATES`, which is not a Galaxy option.
- `issues/closed/24445/index.md` is a stale record.

## Reviews

Each round had a normal review, a Codex review, a strict maintainability review, a test challenge and an E2E polish; debriefs are beside this file, older rounds under `earlier_drafts/`. Declined review points, with reasons, are in [codex_review.md](codex_review.md): a mount-fetch race, name-based panel helpers, older-server compatibility, checking that a real job's process ends, the SSE event type, and duplicated `wait_on` calls.

## Not covered

- The tool card's grid for a job with several entry points.
- Stopped-elsewhere behavior under SSE, until the bug above is fixed.
- Real containers and the proxy; nothing here needs Docker.

## Follow-ups

- `galaxy_ui_driver` can drop `fbb369bf97c` and `8e06fb292dc` once this lands.
- Screenshots of each page are described in [screenshot_debrief.md](screenshot_debrief.md).
