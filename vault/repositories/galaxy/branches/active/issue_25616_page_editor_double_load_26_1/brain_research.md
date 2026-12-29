```yaml
documents:
  - path: vault/projects/history_markdown/EMPTY_SAVE_BUG_PLAN.md
    why: Earlier bug where the HistoryPageView v-if chain unmounted PageEditorView; explains the outer error alert guard and clearCurrentPage (not $reset) on editor unmount.
    load_when: Editing the HistoryPageView template or store cleanup, or writing view tests.
  - path: vault/repositories/galaxy/issues/wip/25616/debrief.md
    why: How the mount/unmount/mount sequence was confirmed, why the single mount is the essential half of the fix, and what was never checked (26.1 browser run, standalone editor, cell editor).
    load_when: Planning tests or browser verification.
  - path: vault/projects/history_markdown/HISTORY_MARKDOWN_ARCHITECTURE.md
    why: Map of the routes, HistoryPageView, PageEditorView and pageEditorStore; its chat panel and line count details are out of date.
    load_when: Orienting on which hosts and routes render the editor.
research_requests: []
```
