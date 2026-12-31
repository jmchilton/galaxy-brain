# `selenium_interactive_tool_tests_alt_original_scope`

The pure extraction from `galaxy_ui_driver`, at `74dbd0e3199` on the `jmchilton` remote: four commits on `dev` at `16190f537e1`.

It holds the shared entry point stubs, the `interactive_tools` panel selectors and helpers, and two tests: `test_interactive_tools_panel_running_and_stop` and `test_interactive_tools_panel_shows_second_tool`. It includes the first round's test challenge, E2E polish and Codex review fixes.

The parent branch adds the first scope expansion on top: more panel tests, the activity count, the center frame, the list page, the history item and the SSE variants, with the selectors, attributes and stubs they need.

Known flaw, fixed on the parent: its `data-state="running"` attribute on the panel's active tools matches Galaxy's global history state styles and gives a Running tool a background color. The parent uses `data-entry-point-state`.
