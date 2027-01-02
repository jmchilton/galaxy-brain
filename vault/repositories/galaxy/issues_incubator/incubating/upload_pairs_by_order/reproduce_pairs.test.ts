/**
 * Shows which pairs the upload form builds, and which pairs the list builders make from the same files.
 * Copy to client/src/utils/ in a Galaxy checkout and run with
 * `NODE_OPTIONS=--no-experimental-webstorage npx vitest run src/utils/reproduce_pairs.test.ts`.
 */
import { describe, expect, it } from "vitest";

import { autoPairWithCommonFilters, COMMON_FILTERS } from "@/components/Collections/pairing";
import { buildCollectionUploadPayload } from "@/utils/upload";

const gz = (names: string[]) => names.map((name) => `${name}.fastq.gz`);
const short = (name: string) => name.replace(".fastq.gz", "");

/** The pairs in the request of the upload form, as "name: forward + reverse". */
function formPairs(names: string[]) {
    const items = names.map((name) => ({
        src: "url" as const,
        url: `https://example.org/${name}`,
        name,
        historyId: "h",
        dbkey: "?",
        ext: "auto",
        space_to_tab: false,
        to_posix_lines: false,
        deferred: false,
    }));
    const payload = buildCollectionUploadPayload(items as never, {
        collectionName: "c",
        collectionType: "list:paired",
    });
    const pairs = (payload.targets[0] as any).elements;
    for (const pair of pairs) {
        // The original names are not in the request
        expect(pair.elements.map((e: any) => e.name)).toEqual(["forward", "reverse"]);
        expect(pair.elements.every((e: any) => e.created_from_basename === undefined)).toBe(true);
    }
    const file = (e: any) => short(e.url.split("/").pop());
    return pairs.map((p: any) => `${p.name}: ${file(p.elements[0])} + ${file(p.elements[1])}`);
}

/** The pairs that the list builders make. */
function builderPairs(names: string[]) {
    const { pairs, unpaired } = autoPairWithCommonFilters(
        names.map((name) => ({ name })),
        true,
    );
    return {
        pairs: pairs.map((p) => `${p.name}: ${short(p.forward.name)} + ${short(p.reverse.name)}`),
        unpaired: unpaired.map((u) => short(u.name)),
    };
}

/** A possible check for a warning: does any known naming scheme explain the pair? */
function checkPair(forward: string, reverse: string) {
    const schemes = Object.values(COMMON_FILTERS);
    /** The name without the mark, for each place where the mark occurs. */
    const without = (name: string, mark: string) => {
        const parts = name.split(mark);
        return parts.slice(1).map((_, i) => parts.slice(0, i + 1).join(mark) + parts.slice(i + 1).join(mark));
    };
    const fits = (f: string, r: string) =>
        schemes.some(([a, b]) => without(f, a).some((name) => without(r, b).includes(name)));
    const marked = (n: string) => schemes.some(([a, b]) => n.includes(a) || n.includes(b));
    if (fits(forward, reverse)) {
        return "ok";
    }
    if (fits(reverse, forward)) {
        return "swapped";
    }
    return marked(forward) && marked(reverse) ? "mismatch" : "unknown";
}
const check = (names: string[]) => names.flatMap((name, i) => (i % 2 ? [] : [checkPair(name, names[i + 1]!)]));

describe("pairs of the upload form", () => {
    it("pairs forward files with each other if they were added first", () => {
        const names = gz(["S1_R1", "S2_R1", "S1_R2", "S2_R2"]);
        expect(formPairs(names)).toEqual(["S1: S1_R1 + S2_R1", "S2: S1_R2 + S2_R2"]);
        expect(builderPairs(names)).toEqual({ pairs: ["S1: S1_R1 + S1_R2", "S2: S2_R1 + S2_R2"], unpaired: [] });
        expect(check(names)).toEqual(["mismatch", "mismatch"]);
    });

    it("swaps forward and reverse if the table is sorted from Z to A", () => {
        const names = gz(["S2_2", "S2_1", "S1_2", "S1_1"]);
        expect(formPairs(names)).toEqual(["S2: S2_2 + S2_1", "S1: S1_2 + S1_1"]);
        expect(builderPairs(names)).toEqual({ pairs: ["S2: S2_1 + S2_2", "S1: S1_1 + S1_2"], unpaired: [] });
        expect(check(names)).toEqual(["swapped", "swapped"]);
    });

    it("gives swapped _R1 and _R2 files an odd name", () => {
        const names = gz(["S1_R2", "S1_R1"]);
        expect(formPairs(names)).toEqual(["S1_R: S1_R2 + S1_R1"]);
        expect(check(names)).toEqual(["swapped"]);
    });

    it("mixes samples if two files are missing", () => {
        const names = gz(["S1_R1", "S2_R1", "S2_R2", "S3_R1"]);
        expect(formPairs(names)).toEqual(["S1: S1_R1 + S2_R1", "S: S2_R2 + S3_R1"]);
        expect(builderPairs(names)).toEqual({ pairs: ["S2: S2_R1 + S2_R2"], unpaired: ["S1_R1", "S3_R1"] });
        expect(check(names)).toEqual(["mismatch", "mismatch"]);
    });
});

describe("limits of pairing by name", () => {
    it("knows no scheme for these names, but the form pairs them by order", () => {
        const names = gz(["A_fwd", "A_rev", "B_fwd", "B_rev"]);
        expect(formPairs(names)).toEqual(["A: A_fwd + A_rev", "B: B_fwd + B_rev"]);
        expect(builderPairs(names).pairs).toEqual([]);
        expect(check(names)).toEqual(["unknown", "unknown"]);
    });

    it("takes _R in Rep1 for the mark of a reverse file", () => {
        const names = gz(["wt_Rep1_1", "wt_Rep1_2", "wt_Rep2_1", "wt_Rep2_2"]);
        expect(formPairs(names)[0]).toContain("wt_Rep1_1 + wt_Rep1_2");
        expect(builderPairs(names).pairs).toEqual([]);
        expect(check(names)).toEqual(["ok", "ok"]);
    });

    it("finds no pair if the sample number looks like the mark of a file", () => {
        const names = gz(["s_12_1", "s_12_2"]);
        expect(formPairs(names)[0]).toContain("s_12_1 + s_12_2");
        expect(builderPairs(names).pairs).toEqual([]);
        expect(check(names)).toEqual(["ok"]);
    });

    it("gives false alarms if _1 is not the read", () => {
        expect(check(gz(["donor_1_fwd", "donor_1_rev", "treated_1", "control_1"]))).toEqual(["mismatch", "mismatch"]);
    });

    it("pairs two replicates if the replicate and the read both have a number", () => {
        const names = gz(["wt_1_1", "wt_2_1", "wt_1_2", "wt_2_2"]);
        expect(builderPairs(names).pairs).toEqual(["wt_1: wt_1_1 + wt_2_1", "wt_2: wt_1_2 + wt_2_2"]);
        // The simple check misses this too
        expect(check(names)).toEqual(["ok", "ok"]);
    });
});
