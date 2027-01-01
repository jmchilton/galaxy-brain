// What the rule builder sends for samples with one file, when "Optional Paired-end Indicator" is mapped.
// Copy to client/src/components/ and run: npx vitest run src/components/reproduce_rule_builder.test.js
// (on 25.1: remove the import of vitest and run it with yarn jest)
import { expect, it } from "vitest";

import RuleCollectionBuilder from "./RuleCollectionBuilder.vue";

const COMPUTED = [
    "mappingAsDict",
    "collectionType",
    "exisistingDatasets",
    "validName",
    "validRules",
    "validOnlyOnePath",
    "validSourceColumn",
    "validIdentifierColumns",
    "validInput",
    "validityErrorMessages",
];

const COMPLETE_PAIRS = [
    ["both", "1"],
    ["both", "2"],
];

const LONE_FILES = [
    ["only forward", "1"],
    ["only reverse", "2"],
    ["only unpaired", "u"],
];

// The builder's own methods and checks, without rendering it.
function builderFor(elementsType, samples) {
    const builder = {
        ...RuleCollectionBuilder.methods,
        state: "build",
        errorMessage: "",
        collectionName: "c",
        importType: "collections",
        elementsType,
        colHeaders: ["A", "B", "C"],
        saveSession: () => {},
        sent: [],
        $emit(event, request) {
            this.sent.push([event, request]);
        },
        rules: [],
        mapping: [
            { type: "url", columns: [0] },
            { type: "list_identifiers", columns: [1] },
            { type: "paired_or_unpaired_identifier", columns: [2] },
        ],
        hotData: {
            data: samples.map(([sample, indicator]) => ["https://example.org/a.txt", sample, indicator]),
            sources: samples.map((_, index) => ({ id: `id${index}` })),
        },
    };
    for (const name of COMPUTED) {
        const get = () => RuleCollectionBuilder.computed[name].call(builder);
        Object.defineProperty(builder, name, { get });
    }
    return builder;
}

it("sends a lone file as forward or reverse, for links", () => {
    const builder = builderFor("raw", [...COMPLETE_PAIRS, ...LONE_FILES]);
    expect(builder.collectionType).toBe("list:paired_or_unpaired");
    expect(builder.validInput).toBe(true);
    expect(builder.validityErrorMessages).toEqual([]);

    const elements = builder.creationElementsForFetch().c;
    expect(elements.map((e) => [e.name, e.elements.map((child) => child.name)])).toEqual([
        ["both", ["forward", "reverse"]],
        ["only forward", ["forward"]], // the indicator's help text promises "unpaired"
        ["only reverse", ["reverse"]],
        ["only unpaired", ["unpaired"]],
    ]);
    expect(builder.state).toBe("build");
});

// For datasets in the history every list:paired_or_unpaired fails, also if all pairs are complete.
it("sends nothing and keeps waiting, for datasets in the history", async () => {
    const builder = builderFor("datasets", COMPLETE_PAIRS);
    expect(builder.validInput).toBe(true);
    await expect((async () => builder.createCollection())()).rejects.toThrow(
        "Cannot read properties of undefined (reading 'forward')",
    );
    expect(builder.state).toBe("wait");
    expect(builder.errorMessage).toBe("");
    expect(builder.sent).toEqual([]);
});

it("sends a lone file as it is for datasets in the history, with two list identifiers", async () => {
    const builder = builderFor("datasets", LONE_FILES);
    builder.mapping[1].columns = [1, 1];
    expect(builder.collectionType).toBe("list:list:paired_or_unpaired");
    await builder.createCollection();
    const [[event, [request]]] = builder.sent;
    expect(event).toBe("onAttemptCreate");
    const pairs = request.elementIdentifiers.map((outer) => outer.element_identifiers[0]);
    expect(pairs.map((e) => [e.name, e.element_identifiers.map((child) => child.name)])).toEqual([
        ["only forward", ["forward"]],
        ["only reverse", ["reverse"]],
        ["only unpaired", ["unpaired"]],
    ]);
});
