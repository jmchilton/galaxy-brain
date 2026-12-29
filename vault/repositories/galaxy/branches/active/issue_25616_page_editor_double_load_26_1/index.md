---
upstream_base_branch: release_26.1
---

# issue_25616_page_editor_double_load_26_1

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:issue_25616_page_editor_double_load_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25616_page_editor_double_load_26_1)

Loads a notebook or report once when its editor opens, so a late answer no longer replaces typed text, and keeps the text of copied reports ([#25616](https://github.com/galaxyproject/galaxy/issues/25616), [issue record](../../../issues/wip/25616/index.md)).

## Status

Implemented, hardened and pushed at `892a3b0e2e7`. Waiting for a scope decision: stop pulling users to a finished copy or new page after they have moved on? See [implementation_debrief.md](implementation_debrief.md).

No PR.

CI is running on the fork.
