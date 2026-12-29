# Text typed right after opening a notebook or report editor is silently erased

Opening the editor for a history notebook or an invocation report fetches the page twice, and when the second answer arrives it replaces whatever has been typed since the first.

Nothing tells the user. **Save** stays disabled ("There are no changes to save…"), because the store resets its "original" text at the same moment, so the editor looks as if nothing was ever typed.

Seen in a browser by typing as soon as the editor appears, with one of the two `GET /api/pages/{id}` requests held back for 3 seconds. "Lost" means the typed text was there 0.3 s after typing and gone about 5 s later. Every open made exactly two GETs of the page.

| Editor opened | Nothing held back | First GET held | Second GET held |
| --- | --- | --- | --- |
| New invocation report (**Report** > **Edit** > **Create Report**) | ✅ kept | ❌ lost | ❌ lost |
| Existing invocation report (reports list > **Edit**) | ✅ kept, 5 of 5 | ❌ lost, 3 of 4 | ❌ lost, 2 of 2 |
| Existing history notebook (notebooks list > **Edit**) | ✅ kept, 9 of 9 | ❌ lost, 2 of 2 | ❌ lost, 2 of 2 |

In the one run that kept its text with the first GET held, both answers had already arrived before the script typed.

Without the delay the two requests start about 0.1 s apart and both finish within about 0.2 s, so on a fast server only a script or a paste is quick enough. On a slow or busy server the gap is as long as the slower request. We hit it once without any delay, on a loaded machine: a scripted run typed its text and then waited two minutes for a **Save** button that never enabled.

<details><summary>Why the page is fetched twice</summary>

The route `/histories/:historyId/pages/:pageId` renders `HistoryPageView`, which mounts `PageEditorView`, removes it, and mounts it again:

```text
HistoryPageView first render          isLoadingList = false
  <PageEditorView> mounted            -> store.loadPage(pageId)      GET /api/pages/{id}  (1)
HistoryPageView onMounted
  store.loadPages(historyId)          isLoadingList = true           GET /api/pages
  template shows "Loading…" instead
  <PageEditorView> unmounted          -> store.clearCurrentPage()
GET /api/pages answers                isLoadingList = false
  <PageEditorView> mounted again      -> store.loadPage(pageId)      GET /api/pages/{id}  (2)
```

The editor is shown as soon as either answer arrives (`store.hasCurrentPage`). `loadPageById` in `pageEditorStore.ts` then applies every answer without checking what happened in between:

```ts
const data = await fetchHistoryPage(pageId);
currentPage.value = data;
const editorContent = data.content_editor ?? data.content ?? "";
originalContent.value = editorContent;
currentContent.value = editorContent; // typed text is gone, and isDirty is false again
```

Nothing in this path is specific to new reports. `Analysis.vue` keys its `<router-view>` on the route's full path, so `HistoryPageView` is mounted fresh on every visit to this route, and the test below opens an existing page. The standalone editor at `/pages/editor` mounts `PageEditorView` directly and was not checked.

</details>

<details><summary>Reproduction (vitest, fails on dev cf8586b5346)</summary>

New file `client/src/components/PageEditor/HistoryPageViewDoubleLoad.test.ts`. It uses the real store and the real `HistoryPageView` and `PageEditorView`, with the API mocked and the editor's children stubbed.

```ts
import { getLocalVue } from "@tests/vitest/helpers";
import { shallowMount } from "@vue/test-utils";
import flushPromises from "flush-promises";
import { createPinia, type Pinia, setActivePinia } from "pinia";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useServerMock } from "@/api/client/__mocks__";
import { usePageEditorStore } from "@/stores/pageEditorStore";

import HistoryPageView from "./HistoryPageView.vue";

vi.mock("@/composables/config", () => ({
    useConfig: vi.fn(() => ({ config: { value: {} }, isConfigLoaded: { value: true } })),
}));
vi.mock("vue-router", async (importOriginal) => ({
    ...((await importOriginal()) as Record<string, unknown>),
    useRouter: vi.fn(() => ({ push: vi.fn() })),
    useRoute: vi.fn(() => ({ params: {} })),
}));
vi.mock("@/stores/historyStore", () => ({
    useHistoryStore: vi.fn(() => ({ getHistoryById: vi.fn(() => undefined) })),
}));
vi.mock("@/stores/userStore", () => ({
    useUserStore: vi.fn(() => ({ matchesCurrentUsername: vi.fn(() => true) })),
}));
vi.mock("@/stores/userStore.js", () => ({
    useUserStore: vi.fn(() => ({ matchesCurrentUsername: vi.fn(() => true) })),
}));
vi.mock("@/components/Markdown/MarkdownEditor.vue", () => ({ default: { template: "<div />" } }));
vi.mock("./PageDisplayOnly.vue", () => ({ default: { template: "<div />" } }));
vi.mock("./PageRevisionView.vue", () => ({ default: { template: "<div />" } }));
vi.mock("./ObjectPermissionsModal.vue", () => ({ default: { template: "<div />" } }));
vi.mock("@/app", () => ({ getGalaxyInstance: vi.fn(() => ({ frame: { active: false } })) }));

const PAGE = {
    id: "page-1",
    history_id: "history-1",
    title: "Report",
    content: "stored text",
    content_editor: "stored text",
    content_format: "markdown",
    username: "me",
    deleted: false,
};

const { server, http } = useServerMock();
const localVue = getLocalVue();
let pinia: Pinia;

describe("HistoryPageView in edit mode", () => {
    beforeEach(() => {
        pinia = createPinia();
        setActivePinia(pinia);
    });

    it("loads the page once and keeps what was typed", async () => {
        const pageGets: Array<() => void> = [];
        server.use(
            http.get("/api/pages", ({ response }: any) => response(200).json([PAGE])) as any,
            http.get("/api/pages/{id}", async ({ response }: any) => {
                // hold every answer until the test releases it
                await new Promise<void>((resolve) => pageGets.push(resolve));
                return response(200).json(PAGE);
            }) as any,
        );

        shallowMount(HistoryPageView as object, {
            localVue,
            pinia,
            propsData: { historyId: "history-1", pageId: "page-1" },
            stubs: { PageEditorView: false },
        });
        const store = usePageEditorStore();

        await vi.waitFor(() => expect(pageGets.length).toBeGreaterThan(0));
        pageGets[0]!(); // the first answer arrives, the editor shows "stored text"
        await vi.waitFor(() => expect(store.currentContent).toBe("stored text"));
        await flushPromises();

        store.updateContent("stored text\nTYPED EARLY"); // the user types

        await new Promise((r) => setTimeout(r, 200));
        const getCount = pageGets.length;
        pageGets.slice(1).forEach((release) => release()); // any later answer arrives
        await new Promise((r) => setTimeout(r, 200));
        await flushPromises();

        expect.soft(getCount).toBe(1);
        expect.soft(store.currentContent).toBe("stored text\nTYPED EARLY");
        expect.soft(store.isDirty).toBe(true);
    });
});
```

```
AssertionError: expected 2 to be 1
AssertionError: expected 'stored text' to be 'stored text\nTYPED EARLY'
AssertionError: expected false to be true
```

</details>

<details><summary>How the request was held back in the browser (Playwright, Python)</summary>

```python
seen = []

def hold(route):
    if route.request.method == "GET":
        seen.append(1)
        if len(seen) == nth:  # 1 or 2
            page.wait_for_timeout(3000)
    route.continue_()

page.route(re.compile(r"/api/pages/[0-9a-f]+(\?.*)?$"), hold)
# On /workflows/invocations/<id>/report: click Edit, click "Create Report", wait for the textarea
old = textarea.input_value()
textarea.fill(old + "\nTYPED EARLY\n")
page.wait_for_timeout(5000)
print("TYPED EARLY" in textarea.input_value())  # False
```

</details>

## Context

Bug found while replaying a [Galaxy Field Guides](https://github.com/jmchilton/galaxy-field-guides) tutorial in a browser. Only the editor's text mode was tried. The browser runs were on `dev` at `45e37b0e79c1` plus 🔀 #25498, which adds a phone layout and touches neither `HistoryPageView.vue` nor `pageEditorStore.ts`. The vitest fails on plain `dev` at `cf8586b5346`. `HistoryPageView` has rendered the editor behind its list-loading alert since 🔀 #22361 (26.1), and `release_26.1` and `release_26.2` have the same template branches, the same mount and unmount hooks in `PageEditorView`, and an identical `loadPageById`. Not run on those branches.

## Proposed Approach

Fix both halves. Stop `HistoryPageView` from removing the editor while the page list loads, so the page is fetched once. And make `loadPageById` ignore an answer once a newer request has started, so an answer from a superseded request is never applied, whoever calls it.

<details><summary>Approach details</summary>

- `HistoryPageView.vue`: show the list-loading alert only where the list is shown (`!pageId`), or load the list before rendering the editor. Either way `PageEditorView` mounts once.
- `pageEditorStore.ts`: keep a request counter in `loadPageById` and drop answers from superseded requests. The same counter can keep `isLoadingPage` true until the newest request is done; today the first answer clears it while a second load is still open.
- After a new report is created, `createPage` has already put the page in the store, and the route change fetches it again. Skipping that fetch is optional once the above is in.
- Tests, red first: the vitest above, plus a store test that resolves two `loadPageById` calls out of order.

</details>

## Alternative Approaches

Fixing only the store is not enough: the second request starts only after the page list answers, so when the first answer lands before that, it is not superseded yet, the editor shows it, and the second answer still replaces what was typed. It would also leave the editor flashing in, out and in again, with a wasted request, on every open. Fixing only the remount would leave `loadPageById` trusting every late answer, and it has other callers (`restoreRevision`, the display-only watchers). Making the editor read-only while a load is open hides the race instead of removing it. We prefer the two small fixes together.

<details><summary>Alternatives In Detail</summary>

### Alternative: Keep typed text when an answer arrives late

<details><summary>Description</summary>

#### Details

In `loadPageById`, remember `currentContent` when the request starts and skip the assignment if it changed before the answer arrived.

#### Why the proposed approach is preferred

It keeps the text but not the cause: the editor is still mounted twice and the page fetched twice. It also needs the same care for the title. Loading once removes the cause, and dropping superseded answers doesn't depend on what the user did.

</details>

### Alternative: Read-only editor while a page load is open

<details><summary>Description</summary>

#### Details

Disable the editor while `isLoadingPage` is true.

#### Why the proposed approach is preferred

`isLoadingPage` is a single flag shared by overlapping loads, so the first answer clears it while the second is still open. It would need a counter anyway, and the user would still see the editor appear twice.

</details>

</details>
