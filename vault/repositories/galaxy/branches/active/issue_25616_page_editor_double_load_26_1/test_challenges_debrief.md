Run via Claude Opus at high effort.

**Since then, everything proposed here was taken** (`a6938e8b179`): the three tests are in the second baseline commit, and the selector is in `navigation.yml`. The new E2E test and the API tests have been run and pass. The E2E test is in `2f889a6b5ee`, not a baseline commit, because it was never run on base code. `HistoryPageView`'s watcher stays: it is older than the branch and does no harm.

Covers every test the branch adds or changes at `70960d1e660`. No product code was changed. Nothing was dropped. Two kinds of gap turned up: late answers for revisions and lists had no tests, and neither did two failure messages.

**Not run:** the new E2E test, and the three API tests after they moved to a populator. The machine was needed for other work. They passed black, isort and ruff, and mypy reports nothing in the changed files. The full client type check wasn't run either.

## To decide

1. **Add to the baseline commits.** When creating a page or report fails, a toast is the only sign of it. No test notices if that toast is removed, or if **Edit** stays enabled while a report is being created. The three tests below pass on base code, so they belong in the baseline commits and are not in the worktree. They also pass at the head, and fail when the toast or the disabled state is taken out.
2. **Where the E2E test goes.** By reading, it also passes on base code, where the client sent the report's text itself. That makes it a baseline test too. It needs a run first. Its `.markdown-edit` selector is in the test for now, because `client/src` was frozen for a browser run. It belongs in `navigation.yml`, as `invocations.report_edit_button`.

## Changed

| File | Change | Why |
| --- | --- | --- |
| `pageEditorStore.test.ts` | `loadRevisions` and `loadRevision` added to "when another page is opened before the answer arrives" | `334682c69fd` guards them, but removing the guards failed no test |
| | New: late failures of a restore, a revision list or a revision don't show on the page open now | Same |
| | New: a list request that fails after another history was opened is ignored, and loading continues | Same |
| | One `holdRequests` helper replaces three hand-made ways to hold a request | One of them detected the request by checking a function's `length` |
| `populators.py`, `test_pages_history_attached.py` | `new_history_page` takes `invocation_id`, and `content=None` leaves the content out; the private `_create_page` is gone | The tests built the same request by hand |
| `test_workflow_run.py` | New E2E test `test_edit_runtime_report`: **Edit** on a runtime report opens an editor with the report's text and directives | The server now fills in this text; the unit and API tests each see only one side. A throwaway test checked it before |

## Kept, though the process could argue otherwise

- **Two guards that pass on base code.** They protect against mistakes the branch could make, not old bugs:
  - `HistoryCounter`, "still opens a frame": fails if the new location check comes before the window manager check.
  - API, `test_invocation_page_with_content_requires_accessible_invocation`: base code answered 403 as a side effect of building the report, which is now skipped when content is sent. Judged by reading.
- **A "moved on" test for each caller**, besides the helper's own. Each caller has to note the location before its request, and moving that line after the request fails only that caller's test.
- **"does not load the list for a single page"** asserts a call that isn't made. That is the behavior: one request fewer.
- **Mocked routers** in four component tests. A real `VueRouter`, as in `windowAwareNavigation.test.ts`, would read better, but it would change the baseline tests and older ones.

## No test for

- **Moving on, end to end.** The request has to be held, which only Playwright can do, and there is no helper for it. The component tests cover it.
- **The library toast's address** (`LibraryFolder.vue`). `Toast.test.ts` covers the link itself with real bootstrap-vue and a real router. An E2E test would need untried selectors, and I wasn't sure enough of it without a run.
- **Two second-request cases in the store:** leaving a page while the previous revision loads for a comparison, or while a restored page reloads. Removing either guard fails no test. Both need the user to leave between two quick requests.
- **`HistoryPageView`'s watcher on its props.** Removing it fails no test. `Analysis.vue` rebuilds the view for each URL, so the watcher may not be needed at all.

## Checks

- All eight vitest files: 169 pass, 6 more than before. Prettier is clean and ESLint reports no errors.
- **Baseline commits:** `PageEditorView`, `HistoryCounter` and `InvocationReport` tests as of `d7ad3411430` pass on base client code (39 tests).
- **Everything else on base client code:** the new tests fail, apart from the guard above. The two `pushUnlessMovedOn` tests can only fail there because the function doesn't exist. At the head, "opens the page" fails when the push is removed.
- **The last two commits undone:** 12 tests fail, covering the toast link and every "moved on" case.
- **Single lines undone at the head:** 22 tried. After the changes, six still fail no test: the three that the proposed baseline tests catch, the two store cases above and the watcher.

## Proposed baseline tests

`InvocationReport.test.ts` goes into `d7ad3411430`. `HistoryPageView.test.ts` can go into either baseline commit. The later commits then no longer need to add the `Toast` import.

```diff
diff --git a/client/src/components/PageEditor/HistoryPageView.test.ts b/client/src/components/PageEditor/HistoryPageView.test.ts
index be9f593d1eb..f7be67e352c 100644
--- a/client/src/components/PageEditor/HistoryPageView.test.ts
+++ b/client/src/components/PageEditor/HistoryPageView.test.ts
@@ -5,6 +5,7 @@ import flushPromises from "flush-promises";
 import type { Pinia } from "pinia";
 import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
 
+import { Toast } from "@/composables/toast";
 import { usePageEditorStore } from "@/stores/pageEditorStore";
 
 import HistoryPageList from "./HistoryPageList.vue";
@@ -312,6 +313,20 @@ describe("HistoryPageView", () => {
             expect(mockPush).toHaveBeenCalledWith(`/histories/${HISTORY_ID}/pages/new-page`);
         });
 
+        it("says so when creating a page fails", async () => {
+            const toast = vi.spyOn(Toast, "error");
+            const store = setupListViewStore();
+            vi.mocked(store.createPage).mockRejectedValue(new Error("no more pages"));
+            const wrapper = mountComponent({ historyId: HISTORY_ID });
+            await flushPromises();
+
+            wrapper.findComponent(HistoryPageList).vm.$emit("create");
+            await flushPromises();
+
+            expect(toast).toHaveBeenCalledWith("no more pages", "Failed to create galaxy notebook");
+            expect(mockPush).not.toHaveBeenCalled();
+        });
+
         it("view emit from list navigates to displayOnly URL via pushToFrameOrPage", async () => {
             setupListViewStore([{ id: "nb-1", history_id: HISTORY_ID, title: "NB1" }]);
             const wrapper = mountComponent({ historyId: HISTORY_ID });
diff --git a/client/src/components/Workflow/InvocationReport.test.ts b/client/src/components/Workflow/InvocationReport.test.ts
index b668aa14429..3caed92a641 100644
--- a/client/src/components/Workflow/InvocationReport.test.ts
+++ b/client/src/components/Workflow/InvocationReport.test.ts
@@ -5,6 +5,7 @@ import { createPinia } from "pinia";
 import { beforeEach, describe, expect, it, vi } from "vitest";
 
 import { createHistoryPage, type HistoryPageDetails } from "@/api/pages";
+import { Toast } from "@/composables/toast";
 
 import InvocationReport from "./InvocationReport.vue";
 import Markdown from "@/components/Markdown/Markdown.vue";
@@ -43,6 +44,7 @@ async function clickEdit(propsData: { historyId?: string } = { historyId: "histo
     await flushPromises();
     wrapper.findComponent(Markdown).vm.$emit("onEdit");
     await flushPromises();
+    return wrapper;
 }
 
 describe("InvocationReport", () => {
@@ -71,11 +73,23 @@ describe("InvocationReport", () => {
         expect(mockRouter.push).toHaveBeenCalledWith("/pages/create?invocation_id=invocation-1");
     });
 
-    it("stays on the report when creating one fails", async () => {
+    it("stays on the report and says so when creating one fails", async () => {
+        const toast = vi.spyOn(Toast, "error");
         vi.mocked(createHistoryPage).mockRejectedValue(new Error("no more pages"));
         await clickEdit();
 
-        expect(createHistoryPage).toHaveBeenCalledTimes(1);
+        expect(toast).toHaveBeenCalledWith("no more pages", expect.any(String));
         expect(mockRouter.push).not.toHaveBeenCalled();
     });
+
+    it("disables Edit while the report is being created", async () => {
+        let finish = (_page: HistoryPageDetails) => {};
+        vi.mocked(createHistoryPage).mockImplementation(() => new Promise((resolve) => (finish = resolve)));
+        const wrapper = await clickEdit();
+        expect(wrapper.findComponent(Markdown).props("editButtonConfig").disabled).toBe(true);
+
+        finish(CREATED);
+        await flushPromises();
+        expect(wrapper.findComponent(Markdown).props("editButtonConfig").disabled).toBe(false);
+    });
 });
```
