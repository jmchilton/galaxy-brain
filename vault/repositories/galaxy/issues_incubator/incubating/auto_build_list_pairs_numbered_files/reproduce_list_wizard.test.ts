// Run on release_26.2 (11dcd0b704f) as client/src/components/Collections/ListWizard.repro.test.ts.
// It passes there: it describes what Auto Build List does now, not what it should do.
// On dev (a6a05e651e6) it passes too, with data-collection-type instead of data-which-builder in the last test.
import { createTestingPinia } from "@pinia/testing";
import { getLocalVue, withPlugins } from "@tests/vitest/helpers";
import { mount } from "@vue/test-utils";
import flushPromises from "flush-promises";
import { setActivePinia } from "pinia";
import { describe, expect, it, vi } from "vitest";
import { h, ref } from "vue";

import { HttpResponse, useServerMock } from "@/api/client/__mocks__";
import { useCollectionBuilderItemSelection } from "@/stores/collectionBuilderItemsStore";
import { useHistoryStore } from "@/stores/historyStore";

import ListWizard from "./ListWizard.vue";

vi.mock("vue-router", async (original) => ({
    ...(await original<object>()),
    useRouter: () => ({ push: vi.fn(), resolve: () => ({ path: "/x" }) }),
    useRoute: () => ({}),
}));
vi.mock("@/composables/useAgGrid", () => ({
    useAgGrid: () => ({
        gridApi: ref(null),
        AgGridVue: { name: "AgGridVue", props: ["rowData"], render: () => h("div") },
        onGridReady: () => {},
        resize: () => {},
        theme: "x",
    }),
}));

const { server, http } = useServerMock();

async function open(names: string[], initialAdvanced = false) {
    const posted: any[] = [];
    server.use(
        http.get("/api/configuration", ({ response }) => response(200).json({} as any)),
        http.untyped.all("*", async ({ request }) => {
            if (request.method === "POST") {
                posted.push(await request.json());
            }
            return HttpResponse.json({});
        }),
    );
    const pinia = createTestingPinia({ createSpy: vi.fn, stubActions: false });
    setActivePinia(pinia);
    useHistoryStore().setHistory({ id: "h1", name: "h" } as any);
    useHistoryStore().setCurrentHistoryId("h1");
    const items = names.map((name, i) => ({
        id: name,
        name,
        extension: "tabular",
        hid: i + 1,
        history_content_type: "dataset",
        history_id: "h1",
        deleted: false,
        visible: true,
        state: "ok",
        tags: [],
    }));
    useCollectionBuilderItemSelection().setSelectedItems("h1", items as any);
    const wrapper = mount(ListWizard as any, {
        props: { initialAdvanced },
        global: withPlugins(getLocalVue(true), pinia),
    });
    await flushPromises();
    return { wrapper, posted };
}

/** Opens Auto Build List, types a name, clicks Build, and returns the request and the warning. */
async function autoBuild(names: string[]) {
    const { wrapper, posted } = await open(names);
    const warning = /\d+ unmatched datasets/.exec(wrapper.text())?.[0];
    await wrapper.find("input.collection-name").setValue("my list");
    await flushPromises();
    await wrapper.find(".go-next-btn").trigger("click");
    await flushPromises();
    expect(posted).toHaveLength(1);
    const elements = posted[0].element_identifiers.map((e: any) =>
        e.element_identifiers ? `${e.name}: ${e.element_identifiers.map((p: any) => p.id).join(" + ")}` : e.id,
    );
    return { type: posted[0].collection_type, elements, warning };
}

const numbered = (prefix: string, count: number) => Array.from({ length: count }, (_, i) => `${prefix}_${i + 1}`);

describe("Auto Build List with numbered tables", () => {
    it("pairs the first two of four and leaves out the others", async () => {
        expect(await autoBuild(numbered("culture", 4))).toEqual({
            type: "list:paired",
            elements: ["culture: culture_1 + culture_2"],
            warning: "2 unmatched datasets",
        });
    });

    it("pairs two replicates of each condition without a warning", async () => {
        expect(await autoBuild(["wt_1", "wt_2", "ko_1", "ko_2"])).toEqual({
            type: "list:paired",
            elements: ["wt: wt_1 + wt_2", "ko: ko_1 + ko_2"],
            warning: undefined,
        });
    });

    it("builds a flat list if the numbers have two digits", async () => {
        const { type, elements } = await autoBuild(["culture_01", "culture_02", "culture_03", "culture_04"]);
        expect(type).toBe("list");
        expect(elements).toHaveLength(4);
    });

    it("pairs files with two-digit numbers if there are enough of them", async () => {
        const names = Array.from({ length: 24 }, (_, i) => `culture_${String(i + 1).padStart(2, "0")}`);
        const { type, elements } = await autoBuild(names);
        expect(type).toBe("list:paired");
        expect(elements).toHaveLength(5);
        expect(elements).toContain("culture0: culture_10 + culture_20");
    });

    it("changes its choice with the number of files", async () => {
        expect((await autoBuild(numbered("sample", 9))).type).toBe("list:paired");
        expect((await autoBuild(numbered("sample", 12))).type).toBe("list");
        const many = await autoBuild(numbered("sample", 24));
        expect(many.type).toBe("list:paired");
        expect(many.elements).toHaveLength(6);
        expect(many.elements).toContain("sample0: sample_10 + sample_20");
        expect(many.warning).toBe("12 unmatched datasets");
    });

    it("has the card for pairs chosen already in Advanced Build List", async () => {
        const { wrapper } = await open(numbered("culture", 4), true);
        expect(wrapper.find("[data-which-builder='list:paired']").classes()).toContain("border-primary");
    });
});
