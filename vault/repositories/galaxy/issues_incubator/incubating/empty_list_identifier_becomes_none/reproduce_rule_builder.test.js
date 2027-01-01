// What the rule builder sends for rows with an empty list identifier.
// Copy to client/src/components/ and run: npx vitest run src/components/reproduce_rule_builder.test.js
import { expect, it } from "vitest";

import { forBuilder } from "./Collections/wizard/fetchWorkbooks";
import RuleCollectionBuilder from "./RuleCollectionBuilder.vue";

const COMPUTED = [
    "mappingAsDict",
    "collectionType",
    "validName",
    "validRules",
    "validOnlyOnePath",
    "validSourceColumn",
    "validIdentifierColumns",
    "validInput",
    "validityErrorMessages",
];

// The builder's own methods and checks over a parsed workbook, without rendering it.
function builderFor(rows) {
    const { initialElements, initialMapping } = forBuilder({
        workbook_type: "collection",
        collection_type: "list:list",
        parse_log: [],
        columns: [
            { type: "list_identifiers", type_index: 0, title: "Outer List Identifier" },
            { type: "list_identifiers", type_index: 1, title: "Inner List Identifier" },
            { type: "url", type_index: 0, title: "URI" },
            { type: "file_type", type_index: 0, title: "File type" },
        ],
        rows: rows.map(([group, sample]) => ({
            list_identifiers: group,
            list_identifiers_1: sample,
            url: "https://example.org/a.txt",
            file_type: "txt",
        })),
    });
    const builder = {
        ...RuleCollectionBuilder.methods,
        state: "build",
        errorMessage: "",
        collectionName: "c",
        importType: "collections",
        elementsType: "raw",
        rules: [],
        mapping: initialMapping,
        hotData: { data: initialElements },
    };
    for (const name of COMPUTED) {
        const get = () => RuleCollectionBuilder.computed[name].call(builder);
        Object.defineProperty(builder, name, { get });
    }
    return builder;
}

const identifiers = (elements) => elements.map((e) => (e.elements ? [e.name, identifiers(e.elements)] : e.name));

it("sends the rows without a group as one group with an empty name", () => {
    const builder = builderFor([
        ["treated", "s1"],
        [null, "s2"],
        ["control", "s3"],
        [null, "s4"],
    ]);
    expect(builder.validInput).toBe(true);
    expect(builder.validityErrorMessages).toEqual([]);
    expect(identifiers(builder.creationElementsForFetch().c)).toEqual([
        ["treated", ["s1"]],
        ["", ["s2", "s4"]],
        ["control", ["s3"]],
    ]);
    expect(builder.state).toBe("build");
});

it("sends one empty sample name, but takes two for duplicates", () => {
    const one = builderFor([
        ["treated", "s1"],
        ["treated", null],
    ]);
    expect(identifiers(one.creationElementsForFetch().c)).toEqual([["treated", ["s1", ""]]]);

    const two = builderFor([
        ["treated", null],
        ["treated", null],
    ]);
    two.creationElementsForFetch();
    expect(two.errorMessage).toBe("Duplicate identifiers detected, collection identifiers must be unique.");
});
