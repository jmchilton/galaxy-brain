# Alt: original scope

Branch: [issue_25616_page_editor_double_load_26_1_alt_original_scope](https://github.com/jmchilton/galaxy/tree/issue_25616_page_editor_double_load_26_1_alt_original_scope), head `2ff2881a5e8`.

The narrow fix, client only: `HistoryPageView` keeps the editor mounted while the list loads, the store ignores answers to superseded page loads, and the editor clears the store before it loads. `createPage` still reads shared state, and `HistoryPageView` keeps its own copy of display-only mode.

**Known defect, don't merge as is:** a copied invocation report gets the runtime report's text instead of the copied text, because the client now sends `invocation_id` and the server then ignores `content`. Dropping `invocation_id` for copies avoids that, at the price of the link to the invocation.

It also still has Codex's findings 2 to 4 (see [codex_review.md](../codex_review.md)).
