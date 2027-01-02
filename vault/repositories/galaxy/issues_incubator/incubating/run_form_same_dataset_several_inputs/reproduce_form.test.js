// Put this in client/src/components/Workflow/Run/ and run it with G_MODEL=<G_OUT>.model.json from reproduce_api.py
// and G_RESULT=<result file>. G_EXPANDED=1: expanded form. G_NULL=1: as if the server sent no values.
import { createTestingPinia } from "@pinia/testing";
import { getLocalVue, withPlugins } from "@tests/vitest/helpers";
import { mount } from "@vue/test-utils";
import flushPromises from "flush-promises";
import { readFileSync, writeFileSync } from "fs";
import { expect, it, vi } from "vitest";

import { setMockConfig } from "@/composables/__mocks__/config";

import { WorkflowRunModel } from "./model";

import WorkflowRunForm from "./WorkflowRunForm.vue";
import WorkflowRunFormSimple from "./WorkflowRunFormSimple.vue";

vi.mock("@/composables/config");
vi.mock("vue-router", () => ({ useRoute: vi.fn(() => ({ params: {}, query: {} })), useRouter: vi.fn(() => ({ push: vi.fn() })) }));
vi.mock("@/composables/fileSources", () => ({ useFileSources: () => ({ hasWritable: { value: false } }) }));
setMockConfig({});

it("fills both tabular inputs", async () => {
    const data = JSON.parse(readFileSync(process.env.G_MODEL, "utf8"));
    if (process.env.G_NULL) {
        data.steps.forEach((s) => s.inputs.forEach((i) => (i.value = null)));
    }
    const model = new WorkflowRunModel(data);
    const wrapper = mount(process.env.G_EXPANDED ? WorkflowRunForm : WorkflowRunFormSimple, {
        props: { model, canMutateCurrentHistory: true },
        global: withPlugins(
            getLocalVue(),
            createTestingPinia({
                createSpy: vi.fn,
                initialState: {
                    userStore: { currentUser: { id: "u", email: "u@galaxy.test", isAnonymous: false } },
                    historyStore: { storedCurrentHistoryId: "h", storedHistories: { h: { id: "h", name: "x" } } },
                },
            }),
        ),
    });
    await flushPromises();
    const names = {};
    data.steps.forEach((s) => (s.inputs[0]?.options?.hda || []).forEach((o) => (names[o.id] = o.name)));
    const state = wrapper.vm.$.setupState;
    const fd = process.env.G_EXPANDED
        ? state.inputs
        : state.formData;
    const out = { formData: Object.fromEntries(Object.entries(fd).map(([k, v]) => [k, v?.values?.map((x) => names[x.id])])) };
    out.headers = wrapper.findAll(".ui-form-element").map((w) => ({
        label: w.find("label").exists() ? w.find("label").text() : "",
        badges: w.findAll(".form-element-header-badge").map((b) => [b.attributes("title"), b.attributes("data-title"), b.classes().join(" "), b.find("svg").exists() ? b.find("svg").attributes("data-icon") : ""]),
    }));
    out.validation = wrapper.vm.$.setupState.stepValidation;
    writeFileSync(process.env.G_RESULT, JSON.stringify(out, null, 1));
    expect(Object.keys(fd).length).toBeGreaterThan(0);
});
