The review of `2ff2881a5e8` found one regression and several structural problems. All were fixed except the small points listed below. The branch grew from a client-only fix to a restructure of the page store and views plus a small API fix; the narrow version is kept as [an alt](alts/original_scope.md).

Not acted on:

- **`loadPage` only forwards to `loadPageById`:** left, unrelated to the fix.
- **Standalone pages without a history can't be copied:** they need a slug, which the copy flow doesn't ask for. Edit now says so instead of doing nothing after the user confirms.

<details><summary>Findings and what was done</summary>

1. **Blocker, regression.** The server replaced `content` with the generated report whenever `invocation_id` was sent, so a copied report lost its text. It now generates the report only when no content is sent, and checks access to the invocation in both cases. **Create Report** sends no content, so its result is unchanged. The create form (`PageForm.vue`) already sent the editable report, which was dropped for the display version; now it is kept.
2. **`PageEditorView` renders every single page.** `HistoryPageView` is now the list plus a delegation. The list isn't loaded for a single page; that load was the root cause of #25616.
3. **`resolveCurrentPage` leaves the open view alone.** It no longer replaces the context and list of an open view, and a failed list request rejects instead of creating a page.
4. **`createPage` takes its history and invocation** and returns the page without putting it in the store.
5. **One `setPage`** replaces five copies of the same assignments. Deleting a page also cancels a load in flight.
6. **Request counter** kept inline, since a helper would hide two lines; renamed to match `HistoryList.vue`.
7. **`savePage`** takes what was sent as the baseline, so text typed during a save stays unsaved.
8. **`pageEditUrl`** builds the edit URL for all three callers.

Merging forward: `dev` has an Extract Workflow button in the display-only slot of `HistoryPageView` (`427d5ed5947`). It has to move into `PageEditorView`.

</details>
