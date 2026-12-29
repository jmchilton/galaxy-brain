Run via Claude Opus 5.6 at high effort.

Two small refactorings now come before the fixes, and the 11 commits became 8. The final tree is identical to the old head, 81759d8271a.

## Refactorings

- **Set and clear the open page in one place in the page editor store.** `setPage` replaces the blocks that loading, creating and clearing a page each repeated, and `$reset` uses `clearCurrentPage`. Deleting a page still has its own block here: `clearCurrentPage` also clears revisions and the chat error, which base doesn't do on delete. It changes in the last commit.
- **Build a notebook's editor URL in one place.** `pageEditUrl` and the `PageContext` type replace two hand-built URLs in `HistoryPageView` and `InvocationReport`.

Showing display-only pages in `PageEditorView` was not split out as a refactoring. It removes the list load that caused the issue, so it is the fix.

## Baseline tests

The old baseline commit is dropped: it tested a list-loading alert that single pages no longer show. The new one has two tests of the display-only view that pass on `release_26.1` and are unchanged at the end.

## Fixes

1. Server: keep the content sent when creating a page for an invocation. It comes before the client commits that send `invocation_id` for copies or omit `content`.
2. Load a notebook only once when opening it (fixes the issue).
3. Create new and copied pages in the history and invocation they are for.
4. Leave the open page view alone when the notebook button finds a page.
5. Ignore late answers for a page or list that is no longer open.
