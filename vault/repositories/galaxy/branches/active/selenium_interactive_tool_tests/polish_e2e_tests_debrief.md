Run via Claude Fable 5.2; effort inherited from the coordinating session.

# Polish E2E tests debrief

The 21 tests already met the checklist, so the polish was two selector handles: the Explore tab is now found by a `data-description` instead of its title, and the display page test waits on a status attribute on the page's root instead of on the "No URL available" alert. The commit structure is unchanged (24 commits on `origin/dev`, one test per commit, SSE commit last); the new head is `abd340b0fa3`, not pushed.

## Changes made

In the selectors commit (`f75c234a0e4`, was `d60139a2df6`):

- **`DatasetView.vue`**: `data-description="dataset explore tab"` on the Explore tab. `dataset_view.explore_tab` is now `[data-description='dataset explore tab'] > a.nav-link`.
- **`InteractiveToolFrame.vue`**: the root element carries `data-entry-point-state`, `running` or `starting`, once the tool has been found among the user's active ones. It is the attribute and the vocabulary the panel and the list already have. The `data-description` this branch had put on the "No URL available" alert is gone, so the branch no longer touches that element.
- **`navigation.yml`**: `interactive_tools.frame.no_url` is replaced by `frame.starting` (`.interactive-tool-frame[data-entry-point-state="starting"]`).
- **Commit message**: it no longer says the Explore tab is found by its title.

In its own commit (`9cf9c282b20`, was `f2b6cfa13c5`):

- **`test_interactive_tool_display_starting_then_running`** waits on `frame.starting` instead of `frame.no_url`.

Both went in by fixup and autosquash; the tree before and after the rebase is identical.

## The neutral marker for the Starting display page

A better marker than `frame.no_url` did exist. The test needs to know that the page has loaded and found the tool, and that the tool has no address yet. The alert is how today's page happens to say so, and it is the recorded bug. The root's status attribute says the same thing without naming the alert: a fix that swaps the alert for a "starting" message leaves the test alone. The attribute is unset while the page loads and when the tool is not found, so it cannot match early.

## The card's handles

Left on the ids GCard derives (`[id^="g-card-action-go-to-interactive-tool-"]` and the like). The action and badge ids are declared in `ToolEntryPoints.vue`, the selectors are scoped under `#tool-entry-points`, and `navigation.yml` finds other cards' actions the same way a dozen times (`g-card-action-restore-history-`, `g-card-action-edit-notebook-page-`). A `data-description` would need a new field on GCard's shared action and badge types and three render sites, for no gain in stability.

## Checks

| Check | Result |
|---|---|
| `test_interactive_tool_display_starting_then_running` and `test_dataset_explore_tab_lists_interactive_tools`, Playwright, one run | 2 passed in 87 s |
| ruff and black on `test/integration_selenium` and `navigates_galaxy.py`, at each of the 24 commits (`rebase -x`) | clean |
| prettier on `DatasetView.vue`, `InteractiveToolFrame.vue`, `navigation.yml`; eslint on the two components | clean |
| Vitest, `DatasetView.test.js` | 32 passed, 1 skipped |

`InteractiveToolFrame.vue` has no Vitest file. No Selenium pass, as instructed. The other 19 tests were not rerun; their code and selectors are unchanged.

## Checklist, item by item

- **Selectors through `navigation.yml`.** No CSS or XPath in the tests. What remains raw is not a selector: `href` and `src` reads, `current_url` checks, and direct routes that are the subject of their tests. The command palette test uses only dev's `command_palette_*` helpers and the `command_palette.section` selector.
- **Shared abstractions.** Nothing new to share. The helpers used in more than one file are in the base class or `NavigatesGalaxy`; `_open_list`, `_launch_sleeping_tool` and `_create_running_tool_with_output` each serve one file.
- **Sleeps.** None.
- **Screenshots.** 18 across the three files. Of the eight newest tests, three take none: the card's link ends on the list page, the stopped-from-panel test ends on a page with no frame, and the Starting display page would be a picture of the recorded bug.
- **DOM decoration.** The two attributes above. Checked against `client/src/style` and component styles: only `[data-state=...]` is styled globally (`base.scss`), and nothing styles or selects on `data-entry-point-state`, `data-entry-point-card-state`, `data-tool-id` or any `data-description` value.
- **Client refactoring.** None would improve these tests.

## Considered and left alone

- **`dataset_view.explore` selects on classes** (`.dataset-explore-item`, `.dataset-explore-generic-toggle`, `.dataset-explore-no-match`) with `data-tool-id` and `data-match`. They are dev's, named for the component, and its Vitest uses them too.
- **`DatasetView.test.js` still finds the Explore tab by title.** It is dev's unit test and checks the same element; not changed.
- **Repeated prefixes in `card`, `panel` and `explore`.** `${_}` is only filled in for children reached through a called `_`, so the prefixes stay spelled out, as in the earlier rounds.
- **`list.starting`** (`#status-${id}[data-entry-point-state="starting"]`) is already an id plus an inert attribute.
- **Text assertions** ("Starting", "Running", "0 active", "not found", the palette badge) each sit beside an attribute-based wait and check the visible label itself.
