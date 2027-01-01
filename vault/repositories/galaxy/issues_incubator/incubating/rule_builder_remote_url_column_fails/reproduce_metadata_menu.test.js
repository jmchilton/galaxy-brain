// What each entry of "Add Column from Metadata" does, for every source of rows that has the menu.
// For 26.2 and dev (Vitest). Copy to client/src/components/ and run: NODE_OPTIONS=--no-experimental-webstorage npx vitest run src/components/reproduce_metadata_menu.test.js
// The assertions describe today's behavior, so "remote_files" fails once the bug is fixed.
import { createTestingPinia } from "@pinia/testing";
import { getLocalVue, withPlugins } from "@tests/vitest/helpers";
import { mount } from "@vue/test-utils";
import flushPromises from "flush-promises";
import { beforeEach, expect, it, vi } from "vitest";

import { useServerMock } from "@/api/client/__mocks__";

import RuleCollectionBuilder from "./RuleCollectionBuilder.vue";

const { server, http } = useServerMock();

beforeEach(() => {
    server.use(
        http.get("/api/genomes", ({ response }) => response(200).json([])),
        http.get("/api/datatypes", ({ response }) => response(200).json([])),
    );
});

const URI = "gxfiles://test/a.txt";
const ELEMENTS = {
    remote_files: [{ class: "File", name: "a.txt", uri: URI, path: "a.txt" }],
    ftp: [{ path: "a.txt" }],
    datasets: [{ id: "1", hid: 4, name: "a.txt" }],
    library_datasets: [{ id: "1", name: "a.txt" }],
    collection_contents: {
        collection_type: "list",
        elements: [{ element_identifier: "a", object: { id: "1", tags: ["name:x"] } }],
    },
};

function mountBuilder(elementsType) {
    const pinia = createTestingPinia({ createSpy: vi.fn });
    return mount(RuleCollectionBuilder, {
        props: {
            elementsType,
            importType: elementsType === "remote_files" || elementsType === "ftp" ? "datasets" : "collections",
            initialElements: ELEMENTS[elementsType],
            mode: "wizard",
        },
        global: { ...withPlugins(getLocalVue(), pinia), stubs: { RuleGrid: true } },
    });
}

/** Uses the real editor of the rule. */
async function pickFromMenu(wrapper, pick) {
    wrapper.vm.addNewRule("add_column_metadata");
    await flushPromises();
    await wrapper.find(".rule-edit-add-column-metadata select").setValue(pick);
    await wrapper.find(".rule-edit-add-column-metadata .rule-editor-ok").trigger("click");
    await flushPromises();
}

/** Adds the column and returns what the form shows, or returns all entries of the menu. */
async function addFromMenu(elementsType, pick) {
    const wrapper = mountBuilder(elementsType);
    await flushPromises();
    const validBefore = wrapper.vm.validInput;
    wrapper.vm.addNewRule("add_column_metadata");
    await flushPromises();
    const select = wrapper.find(".rule-edit-add-column-metadata select");
    const options = select.findAll("option").map((option) => option.element.value);
    if (!pick) {
        return options;
    }
    await pickFromMenu(wrapper, pick);
    return {
        cells: wrapper.vm.hotData.data[0],
        error: wrapper.find(".rule-error").exists() ? wrapper.find(".rule-error").text() : null,
        validBefore,
        validAfter: wrapper.vm.validInput,
    };
}

it("shows what every entry does", async () => {
    const seen = {};
    for (const elementsType of Object.keys(ELEMENTS)) {
        for (const option of await addFromMenu(elementsType)) {
            seen[`${elementsType}: ${option}`] = await addFromMenu(elementsType, option);
        }
    }
    const failing = Object.keys(seen).filter((key) => seen[key].error);
    expect(failing).toEqual(["remote_files: url", "remote_files: url_deferred"]);
    expect(seen["remote_files: url"]).toEqual({
        cells: [URI], // only the column that is there from the start
        error: "Unknown metadata type [url]",
        validBefore: true,
        validAfter: false,
    });
});

it("has no entry for the column that is there from the start", async () => {
    const wrapper = mountBuilder("remote_files");
    await flushPromises();
    expect(wrapper.vm.rules).toMatchObject([{ type: "add_column_metadata", value: "uri" }]);
    wrapper.vm.editRule(wrapper.vm.rules[0], 0);
    await flushPromises();
    expect(wrapper.find(".rule-edit-add-column-metadata select").element.selectedIndex).toBe(-1);
});

it("can't bring the URL column back once it is removed", async () => {
    const wrapper = mountBuilder("remote_files");
    await flushPromises();
    wrapper.vm.removeRule(0);
    await pickFromMenu(wrapper, "url");
    expect(wrapper.vm.hotData.data).toEqual([[]]);
    expect(wrapper.find(".rule-error").text()).toBe("Unknown metadata type [url]");
});
