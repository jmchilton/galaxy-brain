// What the rule builder sends for the checksum columns of a parsed workbook.
// Copy to client/src/components/ and run: npx vitest run src/components/reproduce_rule_builder.test.js
// The assertions describe today's behavior, so they fail once the bug is fixed.
import { expect, it } from "vitest";

import { forBuilder } from "./Collections/wizard/fetchWorkbooks";
import RuleCollectionBuilder from "./RuleCollectionBuilder.vue";

// The elements for the fetch request, from the builder's own methods, without rendering it.
function elementsFor(hashType) {
    const { initialElements, initialMapping } = forBuilder({
        workbook_type: "datasets",
        parse_log: [],
        columns: [
            { type: "url", type_index: 0, title: "URI" },
            { type: hashType, type_index: 0, title: "Checksum" },
        ],
        rows: [{ url: "https://example.org/a.txt", [hashType]: "abc" }],
    });
    const builder = {
        ...RuleCollectionBuilder.methods,
        mapping: initialMapping,
        hotData: { data: initialElements },
    };
    builder.mappingAsDict = RuleCollectionBuilder.computed.mappingAsDict.call(builder);
    return builder.creationDatasetsForFetch();
}

it.each([
    ["hash_md5", [{ hash_function: "MD5", hash_value: "abc" }]], // right
    ["hash_sha1", [{ hash_function: "SHA1", hash_value: "abc" }]], // the API wants SHA-1
    ["hash_sha256", [{ hash_function: "SHA256", hash_value: "abc" }]], // the API wants SHA-256
    ["hash_sha512", undefined], // dropped
])("sends a %s column as %j", (hashType, hashes) => {
    expect(elementsFor(hashType)[0].hashes).toEqual(hashes);
});
