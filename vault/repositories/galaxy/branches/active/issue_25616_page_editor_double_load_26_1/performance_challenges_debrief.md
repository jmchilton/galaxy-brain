Run via Claude Opus 5.6.

Every way into the notebook or report editor now fetches the page once instead of twice (three times when copying from an edit URL), and no way in sends more requests in total. One request did go up: copying someone else's page from its edit URL now creates three Markdown editors instead of one, and each fetches the toolbox's plugin list. Patch 1 below fixes that.

**Afterwards:** the later restructure does what both patches proposed, in its own way. It also drops the list requests in `createPage` and in display-only views, listed below as not worth doing here. The table was not measured again. Still open: `Page.to_dict` loading every revision's content.

Tested at `2ff2881a5e8`. This run didn't edit the worktree. Both patches are proposals, handed to the coordinator with the report.

## Requests per action

Counted with a throwaway vitest probe: the real store, views, Markdown editor and Vue Router, with the router view keyed on the full path as in `Analysis.vue`, and MSW as the server. "Base" swaps in the three source files from `release_26.1`. No Galaxy server or browser was involved.

Each cell is page GETs / list GETs / plugin GETs, then the total including creates and report fetches.

| Action | Base | Branch | Patch 1 | Patches 1 + 2 |
| --- | --- | --- | --- | --- |
| Open an edit URL, or **Edit** in the list | 2/1/1, 4 | 1/1/1, 3 | 1/1/1, 3 | 1/0/1, 2 |
| History panel button, page exists | 2/2/1, 5 | 1/2/1, 4 | 1/2/1, 4 | 1/1/1, 3 |
| History panel button, no page yet | 2/2/1, 6 | 1/2/1, 5 | 1/2/1, 5 | 1/1/1, 4 |
| **Create** in the list | 2/2/2, 7 | 1/2/2, 6 | 1/2/1, 5 | 1/1/1, 4 |
| **Create Report** | 2/2/2, 8 | 1/2/2, 7 | 1/2/1, 6 | 1/1/1, 5 |
| **Edit** in a display-only or invocation report view | 2/1/2, 5 | 1/1/2, 4 | 1/1/1, 3 | 1/0/1, 2 |
| Copy from an edit URL | 3/2/1, 7 | **1/2/3**, 7 | 1/2/1, 5 | 1/1/1, 4 |
| Copy from a display-only view | 2/2/2, 7 | 1/2/2, 6 | 1/2/1, 5 | 1/1/1, 4 |
| One editor to another | 2/1/2, 5 | 1/1/2, 4 | 1/1/1, 3 | 1/0/1, 2 |

Unchanged by the branch: list view (one list GET), display-only views (one page, one list), standalone editor (one page, one plugin GET), and a display-only view left before its list arrives (one page, one list). Whether the list or the page answers first makes no difference. Display-only views now send their two requests together instead of one after the other. Nothing here polls.

## Worth doing

**Patch 1: create one Markdown editor per open (`PageEditorView.vue`).** `MarkdownToolBox` requests `/api/plugins?embeddable=True` whenever it is created. Two things create editors that are thrown away:

- `openPage` clears the store in `onMounted`, after the first render. A page left in the store by the previous view gets an editor for that one render. The base does this too.
- After a copy, the store holds the new page while the old view is still open, so the old view shows an editor for it until the list has loaded and the route changes. On the base, the list alert hid this.

The patch clears the store before the first render and shows a page only if its id is the one in the URL. It adds two assertions to existing tests; both fail on the branch and pass with the patch.

**Patch 2: don't fetch the list in edit mode (`HistoryPageView.vue`).** Nothing in the editor shows the list, and leaving the editor resets the store, so the answer is always thrown away. From reading the code, not measured: the list endpoint returns up to 100 pages, and `Page.to_dict` reads `self.revisions` for each one, which loads every revision with its full content just to collect ids. That makes this the request most likely to be expensive on a history with many saved revisions. The patch is optional for this fix, but it is five lines.

With patch 1, and with both patches, the `PageEditor` and `pageEditorStore` tests pass (246, new assertions included). Not run on the patches: type check, ESLint, Prettier.

## Not worth doing here

- **The page GET after `createPage`.** The create response has the same content, so the GET could be skipped. It is one request per created page, though, and skipping it means handing the page across a remount that deliberately clears the store. That is the state this branch just made safe.
- **The list GET inside `createPage`.** All its callers navigate away afterwards, so it is also wasted, and navigation waits for it. A store test pins it. Better as a follow-up than in a release fix.
- **The list GET in display-only views.** Also unused there, but the view shows its loading and error state, and tests on this branch cover that.
- **`Page.to_dict` loading revision content.** A server problem that predates this branch. It deserves its own issue, with a query count and timings from a real database first.

No request-count test was added beyond the two assertions; `fetches the page once and keeps text typed right after it appears` already covers the page GET.
