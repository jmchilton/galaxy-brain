# `selenium_interactive_tool_tests_alt_first_expansion`

The branch after its first scope expansion and a full hardening round, at `8a8cadd38ff` on the `jmchilton` remote: 16 commits on `dev` at `16190f537e1`.

It holds a shared SSE base class for the integration Selenium tests, the entry point stubs, the `interactive_tools` selectors and helpers, and 13 tests of the activity panel, the list page, the display page of a stopped tool and the history item, with the two live update tests rerun under SSE. See [`earlier_drafts/2/`](../earlier_drafts/2/) for its hardening debriefs.

The parent branch adds the second expansion on top: launching through the tool form, a Starting tool on the list page, the dataset view's Explore tab, the display page's state changes and a job with two entry points.
