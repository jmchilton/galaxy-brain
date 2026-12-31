import { appendFileSync } from "node:fs";
const log = (...a) => appendFileSync(process.env.REPRO_OUT, a.map((x) => (typeof x === "string" ? x : JSON.stringify(x))).join(" ") + "\n");
import { createTestingPinia } from "@pinia/testing";
import { createTestRouter, getLocalVue } from "@tests/vitest/helpers";
import { mount } from "@vue/test-utils";
import flushPromises from "flush-promises";
import { setActivePinia } from "pinia";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { HttpResponse, useServerMock } from "@/api/client/__mocks__";
import { useEntryPointStore } from "@/stores/entryPointStore";
import InteractiveToolFrame from "./InteractiveToolFrame.vue";
import ContentItem from "@/components/History/Content/ContentItem.vue";

vi.mock("vue-router", async (o) => ({ ...(await o()), useRoute: vi.fn(() => ({})), useRouter: vi.fn(() => ({})) }));
const { server, http } = useServerMock();
const starting = { model_class: "InteractiveToolEntryPoint", id: "ep1", job_id: "j", name: "it", active: false, output_datasets_ids: ["item_id"] };
const running = { ...starting, active: true, target: "http://it.example/" };
let api;
let pinia;
beforeEach(() => {
    server.use(
        http.untyped.get("/api/entry_points", () => HttpResponse.json(api)),
        http.get("/api/object_stores", ({ response }) => response(200).json([])),
        http.get("/api/datasets/{dataset_id}", ({ response }) => response.untyped(HttpResponse.json({}))),
    );
    pinia = createTestingPinia({ createSpy: vi.fn, stubActions: false });
    setActivePinia(pinia);
});
async function frame() {
    const w = mount(InteractiveToolFrame, { props: { entryId: "ep1" }, global: getLocalVue(), pinia });
    await vi.waitFor(() => expect(w.text()).not.toContain("Loading"));
    await flushPromises();
    return w;
}
const show = (l, w) => log(l, "| iframe:", w.find("iframe").exists(), "| danger:", w.find(".alert-danger").exists() && w.find(".alert-danger").text());
async function poll(data) { api = data; await useEntryPointStore().fetchEntryPoints(); await flushPromises(); }
describe("repro", () => {
    it("frame", async () => {
        api = [starting];
        const w = await frame();
        show("STARTING", w);
        await poll([running]);
        show("RUNNING", w);
        await poll([]);
        show("STOPPED WHILE OPEN", w);
        show("STOPPED FRESH LOAD", await frame());
    });
    it("view", async () => {
        api = [starting];
        await useEntryPointStore().fetchEntryPoints();
        const open = vi.spyOn(window, "open").mockReturnValue(null);
        const w = mount(ContentItem, {
            props: { expandDataset: false, id: 1, isDataset: true, isHistoryItem: true, name: "n", selected: false, selectable: false, filterable: true,
                item: { id: "item_id", history_id: "h", history_content_type: "dataset", tags: [], deleted: false, visible: true, state: "running" } },
            global: getLocalVue(), pinia, router: createTestRouter(),
        });
        await flushPromises();
        const b = w.find(".display-btn");
        log("VIEW BUTTON", b.html().slice(0, 300));
        await b.trigger("click");
        log("OPEN CALLS", open.mock.calls);
    });
});
