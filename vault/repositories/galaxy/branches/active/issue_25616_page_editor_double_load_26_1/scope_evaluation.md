Run via Claude Opus 5.6 at high effort.

**Recommendation: a small expansion. Keep everything on the branch and add one thing (scope 2): a copy or create that finishes after the user has left the view no longer navigates; it shows a toast with a link to the new page.** The branch now ignores late answers for a page or list that is no longer open. The three functions that create a page and then navigate still act on theirs, and the branch already edits all three. This is about 15 lines plus tests, not another restructure. Nothing should be removed. `Page.to_dict` loading every revision is a real problem, but an independent one for its own issue (scope 3).

Evaluated at `81759d8271a` against `origin/release_26.1` (`94bdf315bf7`), by reading the code and notes. Nothing was run.

## Possible Decompositions

Size without the generated `schema.ts`: +747/−519 in 12 files. Sources are +277/−326, tests +470/−193. The commits are being rewritten, so the pieces are described by content.

| Piece | Contents | Changed lines |
| --- | --- | --- |
| **S**, server | `create_page` keeps submitted content, checks invocation access, and starts from the editable report; `CreatePagePayload.content`; API tests; regenerated schema | ~100 |
| **R**, race fix | Editor stays mounted while the list loads; answers to superseded page loads are dropped; store cleared before the editor loads. This is the [original scope](alts/original_scope.md) | ~350, mostly tests |
| **V**, views | `PageEditorView` shows every single page; `createPage` takes its history and invocation; `resolveCurrentPage` leaves the open view alone; `pageEditUrl` | the rest, together with L |
| **L**, late answers | List, save, revision and restore answers for something no longer open; text typed during a save stays unsaved | see V |

S has to come before any client change that sends `invocation_id` with a copy. It can land alone: today's client sends the editable report as `content`, which S keeps. V replaces part of R, so splitting those two means some code is reviewed twice.

- **Option A, one PR.** Baseline tests first, then S, R, V, L as commits. The least work, and no intermediate state to test.
- **Option B, two PRs: S, then the client.** The only cut that follows a natural boundary. S is small, has its own API tests, and can be reviewed by someone who doesn't know the client.
- **Option C, three PRs: S, R, then V + L.** The data-loss fix gets a small PR. R would be the alt branch on top of S, which removes the alt's known defect. Codex's findings 2 to 4 stay open until V lands. This combination has not been built or tested.
- **Option D, split by release: S + R to 26.1, V + L to 26.2.** As C, but the restructure is written where the Extract Workflow button already is. 26.1 users keep the wrong-history copies and late-answer bugs that only V + L fix.

**Merging forward** matters for every option. `release_26.1` merges into `release_26.2` cleanly today (`git merge-tree` on the local refs, 29 December). With this branch, seven files conflict, on 26.2 and on `dev`; with the original scope, only `HistoryPageView.vue` and its test do. Two of the conflicts need care:

- The preview's Extract Workflow button (`427d5ed5947`) has to move from `HistoryPageView` to `PageEditorView`, with its tests.
- 26.2 already keeps text typed during a save as unsaved (`d3ed984bd0f`), so `savePage` was changed on both sides.

A prepared merge branch would spare whoever does the next forward merge.

## Scopes Considered

### 1. As implemented

Notebooks and reports load once, late answers can't replace typed text, and copies keep their text, history and invocation. One view shows all single pages, and creating a page no longer goes through shared state.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue at its cause: single pages no longer load the list</li><li>Fixes related losses in the same code: revision restore, wrong-history copies, reports that lose their edits</li><li>About 50 fewer source lines than before</li></ul> | <ul><li>Large for a release fix, with an API behavior change</li><li>Seven files conflict when merging forward</li><li>Late creates still navigate (scope 2)</li><li>Not run in a browser, according to the notes</li></ul> |

### 2. As implemented, plus: don't navigate after the user has left (recommended)

`PageEditorView.handleEdit`, `HistoryPageView.handleCreate` and `InvocationReport.onEdit` skip the navigation if their view is gone, and show a toast linking to the new page.

| Pros | Cons |
| --- | --- |
| <ul><li>Completes the rule the branch sets: work for a view that is gone doesn't affect the current one</li><li>The user isn't pulled off another page, and input in a form without a leave guard isn't lost</li><li>**Create Report** is slow enough to matter: the report is generated twice, one after the other</li><li>Small, and in functions the branch already changes</li></ul> | <ul><li>Not a regression, and unrelated to the double load</li><li>Someone who left on purpose but still wants the page has to click the toast</li><li>The late error needs the same check, or it shows above another page</li></ul> |

<details><summary>Details</summary>

- **Why not leave it:** [codex_review.md](codex_review.md) declined this because it predates the branch and the page that opens is the one the user asked for. Both are true. But the user has since asked for something else, and that newer request should win.
- **What is at risk:** unsaved notebook text is safe, because `SaveChangesModal` asks first, though the question appears out of nowhere. Forms without such a guard lose their input.
- **How:** an `isUnmounted` flag set in `onUnmounted`, as in `DatasetDetails.vue`. `Toast.success` takes an `href`; check that it works when Galaxy runs under a URL prefix.
- **Errors:** `createPage` writes to `store.error` even if another page is open by then. The two callers that also show a toast don't need that. `PageEditorView` does, but only while it is mounted.
- **Test:** hold the create request, unmount the view, answer, and check that nothing was pushed. One such test per caller.
- **Not included:** the history panel's notebook button, since the panel stays mounted, and `PageForm.vue`, which this branch doesn't touch.

</details>

### 3. Plus: `Page.to_dict` stops loading every revision's content

`to_dict` walks `self.revisions` to collect ids, which loads each revision's full text. It runs for every page in a list, and again on each open, create and save.

| Pros | Cons |
| --- | --- |
| <ul><li>Real cost on pages with many revisions, and it grows with every save</li><li>Helps the page grids too</li></ul> | <ul><li>Independent: loses no text, and lives in a model this branch doesn't touch</li><li>Not measured yet</li><li>Needs a different reviewer and its own query-count test</li></ul> |

**Verdict: not here.** File it as its own issue. The branch already avoids the worst case for single pages by not fetching the list.

<details><summary>Details</summary>

The client only uses the number of revisions (`PageCard.vue`), but `revision_ids` is part of the API, so the ids have to stay. Selecting only the ids fixes the walk. It isn't the whole fix for lists: `latest_revision` is loaded eagerly (`lazy=False`), with its content, for each page.

</details>

### 4. Plus: the server titles a report's page

When a request has an `invocation_id` but no title, the server would use the report's title. `createPage` could then drop its report request and its invocation branch.

| Pros | Cons |
| --- | --- |
| <ul><li>**Create Report** generates the report once instead of twice</li><li>Text and title come from one place</li></ul> | <ul><li>A speed-up, not a fix</li><li>A second API behavior change on a release branch: such pages are now called "Untitled Notebook"</li><li>The "Invocation Report" wording would move to the server</li></ul> |

**Verdict: not here.** A good small follow-up for `dev`.

### 5. Plus: copy more kinds of pages, more completely

Let standalone pages without a history be copied, and link a copy to the source page's invocation even when the URL doesn't name it.

| Pros | Cons |
| --- | --- |
| <ul><li>**Edit** would work on every page a user can see</li><li>Copies would keep their link to the workflow run</li></ul> | <ul><li>Standalone copies need an identifier, so a form or a naming rule: a feature</li><li>The server now checks access to the invocation, so linking automatically could make a copy fail that works today</li></ul> |

**Verdict: not here.** The branch already explains why a standalone page can't be copied, instead of doing nothing.

### 6. Plus: small page fixes that 26.2 already has

The editor title reads "History: undefined" until the history is loaded (`a3e1799268b`), and a failed save from the toolbar leaves an unhandled rejection.

| Pros | Cons |
| --- | --- |
| <ul><li>One and four lines, in files next to this work</li></ul> | <ul><li>Unrelated to loading, copying or late answers</li><li>Already fixed on 26.2 and `dev`</li></ul> |

**Verdict: not here.** Backport them separately if 26.1 should have them.

### 7. Back to the original scope

Client-only race fix, kept as [an alt](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>+53/−17 source lines</li><li>Two conflicting files when merging forward instead of seven</li></ul> | <ul><li>Can't merge as is: copied reports lose their text</li><li>Leaves Codex's findings 2 to 4 open</li><li>Discards reviewed work that fixes further data loss</li></ul> |

**Verdict: no.** If a smaller first PR is wanted, option C or D gets there without dropping anything.

### 8. Current client scope without the API change

Leave `create_page` alone and don't send `invocation_id` for copies.

| Pros | Cons |
| --- | --- |
| <ul><li>No API behavior change in a release</li></ul> | <ul><li>Copied reports lose their link to the invocation</li><li>The API keeps discarding submitted content without saying so</li><li>New reports keep starting from display text, with directives already replaced by their values</li></ul> |

**Verdict: no.** The PR description should say that `content: ""` with an `invocation_id` now creates an empty page.

<details><summary>Smaller points from the notes and the code, none worth a scope change</summary>

- **Skip the page request after a create:** saves one request, but hands state across the remount that the branch just made safe.
- **`deleteCurrentPage`:** a late answer would clear whichever page is open by then, but nothing in the client calls it. Remove it on `dev`.
- **A save that fails after the user left** still shows its error above the next page. Keep it: hiding a failed save is worse.
- **`usePageProposals`:** reads the active page after waiting for a save, so a dismissed AI proposal can be recorded under another page. A separate small fix.
- **`loadPage` only forwards to `loadPageById`,** and **content sent without `content_format` is stored as HTML:** unchanged and unrelated.
- **E2E test:** [test_challenges_debrief.md](test_challenges_debrief.md) explains why one adds little for the race. The existing notebook E2E tests should still run on this branch, since the display-only view now comes from another component.

</details>
