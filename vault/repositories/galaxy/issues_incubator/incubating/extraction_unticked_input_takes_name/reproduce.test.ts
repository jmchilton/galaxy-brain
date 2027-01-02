// Copy to client/src/components/History/ and run from client/:
//   npx vitest run src/components/History/reproduce.test.ts
// Every test says what should happen. On dev a6a05e651e6 and release_26.2 11dcd0b704f only the last two pass.
import { getLocalVue, nth } from "@tests/vitest/helpers";
import { shallowMount, type VueWrapper } from "@vue/test-utils";
import flushPromises from "flush-promises";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { extractWorkflowByIds, extractWorkflowFromHistory, type WorkflowExtractionJob } from "@/api/histories";
import { fetchWorkflowExtractionSummary } from "@/api/pages";

import GFormInput from "../BaseComponents/Form/GFormInput.vue";
import GButton from "../BaseComponents/GButton.vue";
import RenameModal from "../Common/RenameModal.vue";
import WorkflowExtractionCard from "./WorkflowExtraction/WorkflowExtractionCard.vue";
import WorkflowExtractionForm from "./WorkflowExtractionForm.vue";

const mockRoute = vi.hoisted(() => ({ query: {} as Record<string, string> }));

vi.mock("@/api/histories", () => ({ extractWorkflowFromHistory: vi.fn(), extractWorkflowByIds: vi.fn() }));
vi.mock("@/api/pages", () => ({ fetchWorkflowExtractionSummary: vi.fn() }));
vi.mock("@/composables/toast");
vi.mock("vue-router", async (importOriginal) => ({
    ...((await importOriginal()) as object),
    useRoute: () => mockRoute,
    useRouter: () => ({ push: vi.fn(), resolve: () => ({ path: "" }) }),
}));
vi.mock("@/stores/historyStore", () => ({
    useHistoryStore: () => ({ getHistoryNameById: () => "My History", currentHistoryId: "history-1" }),
}));

function input(id: string, { deleted = false, seeded = false } = {}): WorkflowExtractionJob {
    return {
        id: null,
        tool_id: null,
        tool_name: "Input Dataset",
        tool_version: null,
        step_type: "input_dataset",
        checked: !deleted, // as _input_extraction_row does on the server
        seeded,
        tool_version_warning: null,
        outputs: [
            {
                id,
                hid: 1,
                name: "Table",
                history_content_type: "dataset",
                state: deleted ? "error" : "ok",
                deleted,
                exposed: false,
            },
        ],
    } as WorkflowExtractionJob;
}

const localVue = getLocalVue();

async function mountForm(jobs: WorkflowExtractionJob[]) {
    const summary = { history_id: "history-1", jobs, warnings: [] };
    vi.mocked(extractWorkflowFromHistory).mockResolvedValue(summary);
    vi.mocked(fetchWorkflowExtractionSummary).mockResolvedValue(summary);
    vi.mocked(extractWorkflowByIds).mockResolvedValue({ id: "wf" } as Awaited<ReturnType<typeof extractWorkflowByIds>>);
    const wrapper = shallowMount(WorkflowExtractionForm as object, { propsData: { historyId: "history-1" }, localVue });
    await flushPromises();
    return wrapper;
}

async function emitFromCard(wrapper: VueWrapper, index: number, event: "select" | "rename") {
    nth(wrapper.findAllComponents(WorkflowExtractionCard), index).vm.$emit(event);
    await flushPromises();
}

async function rename(wrapper: VueWrapper, index: number, name: string) {
    await emitFromCard(wrapper, index, "rename");
    await (wrapper.findComponent(RenameModal).props("renameAction") as (name: string) => Promise<void>)(name);
    wrapper.findComponent(RenameModal).vm.$emit("close");
    await flushPromises();
}

/** Create the workflow and return the input names sent to the server, by dataset. */
async function createdNames(wrapper: VueWrapper) {
    wrapper.findComponent(GFormInput).vm.$emit("update:modelValue", "My Workflow");
    await flushPromises();
    wrapper.findComponent(GButton).vm.$emit("click");
    await flushPromises();
    const payload = vi.mocked(extractWorkflowByIds).mock.calls[0]![0];
    return Object.fromEntries(payload.hda_ids!.map((id, i) => [id, payload.dataset_names![i]]));
}

describe("names of extracted inputs when another input isn't ticked", () => {
    beforeEach(() => {
        vi.clearAllMocks();
        mockRoute.query = {};
    });

    it("history: a deleted input doesn't take the name", async () => {
        const wrapper = await mountForm([input("failed", { deleted: true }), input("good")]);
        expect(await createdNames(wrapper)).toEqual({ good: "Table" });
    });

    it("history: the input can be renamed to the name", async () => {
        const wrapper = await mountForm([input("failed", { deleted: true }), input("good")]);
        await rename(wrapper, 1, "Table");
        expect(await createdNames(wrapper)).toEqual({ good: "Table" });
    });

    it("history: the name is free once the user unticks the other input", async () => {
        const wrapper = await mountForm([input("first"), input("second")]);
        await emitFromCard(wrapper, 0, "select");
        await rename(wrapper, 1, "Table");
        expect(await createdNames(wrapper)).toEqual({ second: "Table" });
    });

    it.each([true, false])("notebook: an input it doesn't use doesn't take the name (deleted: %s)", async (deleted) => {
        mockRoute.query = { from_page: "page-1" };
        const wrapper = await mountForm([input("unused", { deleted }), input("used", { seeded: true })]);
        expect(await createdNames(wrapper)).toEqual({ used: "Table" });
    });

    it("keeps names unique when the deleted input is ticked too", async () => {
        const wrapper = await mountForm([input("failed", { deleted: true }), input("good")]);
        await emitFromCard(wrapper, 0, "select");
        expect(new Set(Object.values(await createdNames(wrapper)))).toEqual(new Set(["Table", "Table (2)"]));
    });

    it("keeps two ticked inputs apart", async () => {
        const wrapper = await mountForm([input("first"), input("second")]);
        expect(await createdNames(wrapper)).toEqual({ first: "Table", second: "Table (2)" });
    });
});
