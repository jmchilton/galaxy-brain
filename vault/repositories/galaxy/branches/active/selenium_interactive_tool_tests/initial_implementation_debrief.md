# Initial implementation debrief

The pure extraction is on the `jmchilton` remote at `c800eb8f65d`: four commits on upstream `dev` at `16190f537e1`.

1. **Shared entry point stubs.** `test_entry_point_sse.py`'s job and entry point setup moves to `test/integration_selenium/_base_interactive_tools.py`, with a `name` argument and a `_configure_entry_points` helper.
2. **Selectors and helpers.** An `interactive_tools` group in `navigation.yml` and three helpers in `navigates_galaxy.py`: open the panel, wait for a tool to be Running, stop a tool.
3. **`test_interactive_tools_panel_running_and_stop`.**
4. **`test_interactive_tools_panel_shows_second_tool`.**

## Differences from the source commits

- **Selectors.** The source matched on link text, `text-muted` and `title`. This branch adds three inert attributes to `InteractiveToolsPanel.vue` (`data-entry-point-name` and `data-state` on each active tool, `data-description` on its two buttons) and selects on those.
- **Activity button.** The source used `activity_bar.item(id=...)`, which belongs to the Activity Bar group still on `galaxy_ui_driver`. `dev` names activity buttons per group, so this branch adds `interactive_tools.activity`.
- **Left out:** `interactive_tool_open` and the `launch_tool`, `active_tools`, `active_tool_frame`, `active_tool_link` and `active_tool_status` selectors, which no test here uses.

## Checks

| Check | Result |
|---|---|
| Both panel tests and `test_entry_point_sse.py`, Playwright | 4 passed |
| The same, Selenium (Chrome for Testing 159, virtual display) | 4 passed |
| Second-tool test with `4c8e88243a7`'s store change reverted | fails, as it should |
| `InteractiveToolsPanel.test.ts`, `test_navigation_components.py` | pass |
| ruff, black, isort, prettier | clean |

Integration browser tests start their own Galaxy, which has no client build on this host. I ran them with a Vite server proxying to the test's fixed port and `GALAXY_TEST_EXTERNAL_FROM_SELENIUM` pointing at Vite.

## Review

[`subagents/implementation_review.md`](subagents/implementation_review.md): nothing serious; three small points applied.

## Snapshot

```
created .../differential-review/snapshots/20261231T164329Z-implementation-c800eb8f65d7.json
  implementation @ c800eb8f65d7 vs origin/dev (merge-base 16190f537e18)
  first snapshot: 4 commits, 6 files, 9 hunks
```
