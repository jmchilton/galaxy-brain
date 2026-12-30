---
upstream_base_branch: release_26.1
---

# issue_25616_page_editor_double_load_26_1

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:issue_25616_page_editor_double_load_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25616_page_editor_double_load_26_1)

Loads a notebook or report once when its editor opens, so a late answer no longer replaces typed text, keeps the text of copied reports, and stops pulling people to a finished page after they have moved on ([#25616](https://github.com/galaxyproject/galaxy/issues/25616), [issue record](../../../issues/wip/25616/index.md)).

## Status

Implemented, reviewed and pushed at `a6938e8b179`. Ready for John's review; see [implementation_debrief.md](implementation_debrief.md).

No PR.

Fork CI passed at `a6938e8b179`, including Selenium and Playwright. Only macOS startup failed: no macOS runner was ever assigned, as on other branches that day.
