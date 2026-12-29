# Initial implementation debrief

Opening a notebook or report editor fetches the page once, and a late answer no longer replaces typed text ([#25616](https://github.com/galaxyproject/galaxy/issues/25616)). Base `release_26.1`, where the bug first appears (#22361).

- `HistoryPageView`: the list-loading alert shows only for the list and display-only views, so the editor stays mounted. The display-only page load starts with the list load instead of after it.
- `PageEditorView`: clears the store before loading, so a page left there is never offered for editing. Sets the history and invocation again before copying.
- `pageEditorStore`: a counter identifies the newest page load; older answers, errors and flag changes are dropped. Clearing, resetting and creating a page also supersede open loads. An empty copy stays empty.

Choices:

- The store counter instead of `LastQueue`, which waits for the running request and still delivers its answer.
- After **Create Report** the page is still fetched again; skipping that is optional in the issue and not needed for the fix.

Checks: `PageEditor` and `pageEditorStore` vitest pass (249); each new test was seen failing without its fix. The full client type check passed on `76724bff585` and has to be rerun. Nothing was run in a browser. Review: [subagents/implementation_review.md](subagents/implementation_review.md).

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/issue_25616_page_editor_double_load_26_1/differential-review/snapshots/20261229T201814Z-implementation-247d956db018.json
  implementation @ 247d956db018 vs origin/release_26.1 (merge-base 94bdf315bf77)
  first snapshot: 5 commits, 5 files, 20 hunks
```
